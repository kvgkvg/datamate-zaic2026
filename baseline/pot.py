"""Prepare prompts offline, then execute collected model code locally."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import os
from pathlib import Path
import pickle
import re
import signal
import subprocess
import sys
import tempfile

from llm.batch import prepare, write_jsonl
from scripts.common import ROOT, DATA_ROOT, read_jsonl
from scripts.inventory import build_inventory, compact_inventory, load_inventory, read_shop, reader

RUN_DIR = ROOT / 'artifacts/runs/pot_baseline'
CACHE_DIR = ROOT / 'artifacts/cache'
OUTPUT_CONTRACT = '''
Write Python code only, preferably one fenced python block. Define exactly one
function solve(frames, as_of). frames is dict[str, pandas.DataFrame]; keys are
exact source names below and ALL cells are raw strings, including numeric/date
lexemes, empty strings and Excel serials. as_of is the question's ISO date string.
You may import pandas, numpy, datetime, re, decimal, collections and other installed
Python packages. Perform calculations on frames locally; do not embed an answer
from the schema examples. Do not read files, use networking, or modify inputs.
Use the supplied rulebook and shop README for all business and period rules.
Return exactly {"type": TYPE, "answer": VALUE}, or
{"type":"unanswerable", "reason":"why the released data is insufficient"}.
TYPE/format: number and percent => finite JSON number (not string or bool);
date => YYYY-MM-DD or YYYY-MM; boolean => bool; string => str;
list => ordered JSON array; table => {"columns":[str,...],"rows":[[cell,...],...]}.
Table rows must match the number of columns. Preserve names/accents from data.
No id field, extra keys, unit text, formatted currency or percent signs.
Do not print an answer. Return a normal Python dict containing JSON-native values.
'''


def shop_context(inventory, max_bytes=18_000):
    """Full README + all sources/columns; shrink sample detail, never drop schema.

    18k UTF-8 bytes is a conservative ~6k-token budget estimate, not an exact
    tokenizer count. Fail explicitly if even minimal examples cannot fit.
    """
    # Repeated monthly sheets share column layouts. Pool representative examples
    # over that layout instead of repeating the same schema for every sheet.
    layouts = {}
    for source in inventory['sources']:
        layouts.setdefault(tuple(source['columns']), []).append(source)
    for examples, width, top_n in ((5, 100, 5), (3, 64, 3), (3, 24, 2)):
        schemas, sources = [], []
        def shorten(value):
            value = str(value)
            return value if len(value) <= width else value[:width] + '…'
        for names, members in layouts.items():
            columns = {}
            for column in names:
                values, top_counts = {}, {}
                low_cardinality = True
                for source in members:
                    stats = source['column_stats'][column]
                    for value in stats['examples']:
                        values.setdefault(value, None)
                    low_cardinality &= stats['n_distinct'] <= 20
                    for item in stats['top15']:
                        value = item['value']
                        top_counts[value] = top_counts.get(value, 0) + item['count']
                detail = {'examples': [shorten(v) for v in list(values)[:examples]]}
                if low_cardinality and len(top_counts) <= 20:
                    detail['top'] = [[shorten(v), n] for v, n in
                                     sorted(top_counts.items(), key=lambda pair: -pair[1])[:top_n]]
                columns[column] = detail
            schema_id = len(schemas)
            schemas.append(columns)
            sources.extend(dict(name=s['name'], n_rows=s['n_rows'], schema=schema_id) for s in members)
        text = ('Shop README.md:\n' + inventory['readme'] + '\n\nRaw schema '
                '(source.schema indexes schemas; columns/examples are shared across sources '
                'with identical column names; examples are pooled representative raw values, '
                'not rows; long values may be abbreviated; top = [value, count] across that layout):\n' +
                json.dumps(dict(schemas=schemas, sources=sources), ensure_ascii=False, separators=(',', ':')))
        if len(text.encode('utf-8')) <= max_bytes:
            return text
    raise ValueError(f'{inventory["shop"]}: README and schema exceed {max_bytes} byte shop budget')


def make_context(rulebook_path, inventory):
    """The caller must supply the rulebook belonging to this question's split."""
    return [dict(role='system', content=Path(rulebook_path).read_text(encoding='utf-8-sig') +
                 '\n\nOUTPUT CONTRACT\n' + OUTPUT_CONTRACT),
            dict(role='user', content=shop_context(inventory))]


def prepare_run(run_dir=RUN_DIR, data_root=DATA_ROOT, inventory_dir=None, splits=('train', 'public')):
    run_dir, data_root = Path(run_dir), Path(data_root)
    inventory_dir = Path(inventory_dir) if inventory_dir else ROOT / 'artifacts/inventory'
    contexts, requests = {}, []
    for split in splits:
        directory = data_root / ('public_test' if split == 'public' else 'train')
        for question in read_jsonl(directory / 'questions.jsonl').values():
            shop = question['business_id']
            key = f'{split}:{shop}'
            if key not in contexts:
                path = inventory_dir / f'{shop}.json'
                if path.exists():
                    inventory = load_inventory(path)
                    if inventory['split'] != directory.name or inventory['shop'] != shop:
                        raise ValueError(f'{path}: inventory split/shop mismatch')
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps(compact_inventory(build_inventory(directory.name, directory / 'data' / shop)),
                                               ensure_ascii=False), encoding='utf-8')
                    inventory = load_inventory(path)
                contexts[key] = dict(id=key, messages=make_context(directory / 'rulebook.md', inventory))
            requests.append(dict(id=question['id'], context_id=key,
                                 messages=[dict(role='user', content=f'as_of_date: {question["as_of_date"]}\n'
                                                f'Question: {question["question"]}')],
                                 temperature=0, max_tokens=2048, n=1,
                                 extra={'chat_template_kwargs': {'enable_thinking': False}}))
    write_jsonl(run_dir / 'contexts.jsonl', contexts.values())
    write_jsonl(run_dir / 'requests.jsonl', requests)
    return prepare(run_dir / 'requests.jsonl')


def extract_code(text):
    """Accept fenced or plain Python and ignore a possible Qwen thinking preamble."""
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.S).strip()
    blocks = re.findall(r'```([^\n`]*)\n(.*?)(?:```|\Z)', text, flags=re.S)
    candidates = [body.strip() for language, body in blocks if language.strip().lower() in ('python', 'py', 'python3', '')]
    if not candidates:
        candidates = [text]
    for code in candidates:
        try:
            module = ast.parse(code)
        except SyntaxError:
            continue
        functions = [node for node in module.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and node.name == 'solve']
        if len(functions) == 1 and isinstance(functions[0], ast.FunctionDef):
            return code
    # Preserve malformed model code in the trace rather than losing its contents.
    raise ValueError('No syntactically valid Python block defining solve(frames, as_of)')


def valid_answer(answer):
    if not isinstance(answer, dict):
        return False
    kind = answer.get('type')
    if kind == 'unanswerable':
        return set(answer) == {'type', 'reason'} and isinstance(answer['reason'], str)
    if set(answer) != {'type', 'answer'}:
        return False
    value = answer['answer']
    try:
        json.dumps(answer, allow_nan=False)
    except (ValueError, TypeError, OverflowError):
        return False
    def number(v):
        return type(v) in (int, float) and (type(v) is int or math.isfinite(v))
    def scalar(v):
        return isinstance(v, str) or type(v) is bool or v is None or number(v)
    if kind in ('number', 'percent'):
        return number(value)
    if kind == 'boolean':
        return type(value) is bool
    if kind == 'string':
        return isinstance(value, str)
    if kind == 'date':
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}(?:-\d{2})?', value):
            return False
        from datetime import date
        try:
            date.fromisoformat(value if len(value) == 10 else value + '-01')
            return True
        except ValueError:
            return False
    if kind == 'list':
        return isinstance(value, list) and all(scalar(v) for v in value)
    if kind == 'table':
        return (isinstance(value, dict) and set(value) == {'columns', 'rows'} and
                isinstance(value['columns'], list) and all(isinstance(c, str) for c in value['columns']) and
                isinstance(value['rows'], list) and all(isinstance(row, list) and len(row) == len(value['columns'])
                and all(scalar(v) for v in row) for row in value['rows']))
    return False


def cache_frames(shop_folder, cache_dir=CACHE_DIR):
    """Read a shop once per unchanged snapshot; reuse a pickle in each subprocess."""
    folder, cache_dir = Path(shop_folder), Path(cache_dir)
    manifest = [(p.relative_to(folder).as_posix(), p.stat().st_size, p.stat().st_mtime_ns)
                for p in sorted(folder.rglob('*')) if p.is_file() and p.suffix.lower() in reader.TABULAR_SUFFIXES]
    fingerprint = hashlib.sha256((str(folder.resolve()) + json.dumps(manifest) +
                                  Path(reader.__file__).read_text()).encode()).hexdigest()
    destination = cache_dir / f'{folder.name}-{fingerprint[:20]}.pickle'
    if not destination.exists():
        cache_dir.mkdir(parents=True, exist_ok=True)
        frames = read_shop(folder)
        temporary = destination.with_suffix('.tmp')
        with temporary.open('wb') as stream:
            pickle.dump(frames, stream, protocol=pickle.HIGHEST_PROTOCOL)
        temporary.replace(destination)
    return destination


def execute_code(code, frames_path, as_of, timeout=60):
    """Execute in an isolated process; kill its process group on timeout."""
    with tempfile.TemporaryDirectory(prefix='pot-', dir=Path(frames_path).parent) as temporary:
        folder = Path(temporary).resolve()
        (folder / 'code.py').write_text(code, encoding='utf-8')
        result_path = folder / 'result.json'
        with (folder / 'stdout.log').open('w') as out, (folder / 'stderr.log').open('w') as err:
            process = subprocess.Popen([sys.executable, str(ROOT / 'baseline/_worker.py'),
                                        str(Path(frames_path).resolve()), str(folder / 'code.py'),
                                        as_of, str(result_path)], cwd=folder, stdout=out, stderr=err,
                                       start_new_session=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                # Kill only the worker: killpg also took down the parent tree in the gVisor sandbox.
                try:
                    if os.getpgid(process.pid) == process.pid and os.getpgid(process.pid) != os.getpgid(0):
                        os.killpg(process.pid, signal.SIGKILL)
                    else:
                        process.kill()
                except (ProcessLookupError, PermissionError):
                    process.kill()
                process.wait()
                result = dict(error_category='timeout', exception_type='TimeoutExpired',
                              exception=f'solve exceeded {timeout}s', raw_answer=None)
            else:
                if result_path.exists():
                    try:
                        result = json.loads(result_path.read_text(encoding='utf-8'))
                    except (ValueError, OSError):
                        result = dict(error_category='execution_error', exception_type='WorkerProtocolError',
                                      exception='Unreadable worker result', raw_answer=None)
                else:
                    result = dict(error_category='execution_error', exception_type='WorkerExit',
                                  exception=f'Worker exited with status {process.returncode}', raw_answer=None)
        result['stdout'] = (folder / 'stdout.log').read_text(encoding='utf-8', errors='replace')[-20_000:]
        result['stderr'] = (folder / 'stderr.log').read_text(encoding='utf-8', errors='replace')[-20_000:]
        return result


def execute_run(responses_jsonl, run_dir=RUN_DIR, data_root=DATA_ROOT, cache_dir=CACHE_DIR,
                splits=('train', 'public'), timeout=60):
    responses = read_jsonl(responses_jsonl)
    run_dir, data_root = Path(run_dir), Path(data_root)
    traces, caches = [], {}
    for split in splits:
        directory = data_root / ('public_test' if split == 'public' else 'train')
        predictions = []
        for qid, question in read_jsonl(directory / 'questions.jsonl').items():
            trace = dict(id=qid, split=split, business_id=question['business_id'], code='', stdout='',
                         stderr='', raw_answer=None, exception=None, exception_type=None, error_category=None)
            response = responses.get(qid)
            if not response or not response.get('choices'):
                trace.update(error_category='generation_error', exception_type='MissingResponse',
                             exception='No collected model choice for this ID')
            else:
                trace['completion'] = response['choices'][0]
                trace['code'] = response['choices'][0]
                trace['usage'] = response.get('usage', {})
                try:
                    trace['code'] = extract_code(response['choices'][0])
                except (TypeError, ValueError) as exc:
                    trace.update(error_category='extraction_error', exception_type=type(exc).__name__, exception=str(exc))
                else:
                    folder = directory / 'data' / question['business_id']
                    try:
                        if folder not in caches:
                            caches[folder] = cache_frames(folder, cache_dir)
                        trace.update(execute_code(trace['code'], caches[folder], question['as_of_date'], timeout))
                    except Exception as exc:
                        trace.update(error_category='data_error', exception_type=type(exc).__name__, exception=str(exc))
            if trace['error_category'] is None and not valid_answer(trace['raw_answer']):
                trace.update(error_category='invalid_format', exception_type='InvalidAnswer', exception='Invalid solve return value')
            prediction = dict(id=qid, **(trace['raw_answer'] if trace['error_category'] is None else {'type': 'abstain'}))
            predictions.append(prediction)
            traces.append(trace)
        write_jsonl(run_dir / f'{split}_pred.jsonl', predictions)
    # Preserve traces for a previously executed other split.
    trace_path = run_dir / 'trace.jsonl'
    prior = read_jsonl(trace_path).values() if trace_path.exists() else []
    write_jsonl(trace_path, [t for t in prior if t['split'] not in splits] + traces)
    return traces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'execute'))
    parser.add_argument('--responses', type=Path)
    parser.add_argument('--run-dir', type=Path, default=RUN_DIR)
    parser.add_argument('--data-root', type=Path, default=DATA_ROOT)
    parser.add_argument('--inventory-dir', type=Path)
    parser.add_argument('--cache-dir', type=Path, default=CACHE_DIR)
    parser.add_argument('--split', choices=('train', 'public', 'both'), default='both')
    parser.add_argument('--timeout', type=float, default=60)
    args = parser.parse_args()
    splits = ('train', 'public') if args.split == 'both' else (args.split,)
    if args.action == 'prepare':
        print(prepare_run(args.run_dir, args.data_root, args.inventory_dir, splits))
    else:
        if not args.responses:
            parser.error('execute requires --responses')
        traces = execute_run(args.responses, args.run_dir, args.data_root, args.cache_dir, splits, args.timeout)
        print(f'Executed {len(traces)} questions; {sum(t["error_category"] is not None for t in traces)} abstentions')


if __name__ == '__main__':
    main()
