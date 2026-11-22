"""Artifact IO and evaluator access, without any reference-file side effects."""
import importlib.util
import json
from pathlib import Path
import sys
from scripts.common import DATA_ROOT


def read(path):
    path = Path(path)
    if not path.exists(): return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]


def _jsonable(o):
    """Fallback for pandas/numpy/date objects that leak into results."""
    import datetime as _dt
    if hasattr(o, 'isoformat'):
        return o.date().isoformat() if hasattr(o, 'date') and getattr(o, 'hour', 0) == 0 and getattr(o, 'minute', 0) == 0 and not isinstance(o, _dt.date.__class__) and type(o).__name__ in ('Timestamp', 'datetime') else o.isoformat()
    if hasattr(o, 'item'):
        return o.item()
    raise TypeError(f'Object of type {type(o).__name__} is not JSON serializable')


def write(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    with temp.open('w', encoding='utf-8') as stream:
        for row in rows: stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False, default=_jsonable) + '\n')
    temp.replace(path)


def append(path, row):
    with Path(path).open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False, default=_jsonable) + '\n')
        stream.flush()


def repair(path, key='id'):
    """Repair an interrupted final append, rejecting interior corruption/duplicates."""
    path = Path(path)
    if not path.exists(): return []
    rows, seen = [], set()
    with path.open('rb+') as stream:
        while True:
            pos = stream.tell()
            line = stream.readline()
            if not line: break
            try:
                row = json.loads(line)
                value = row[key]
                if value in seen: raise ValueError('duplicate artifact ID')
            except (ValueError, KeyError, UnicodeDecodeError):
                if not line.endswith(b'\n') and not stream.read(1):
                    stream.truncate(pos)
                    break
                raise
            rows.append(row); seen.add(value)
            if not line.endswith(b'\n'):
                stream.seek(0, 2); stream.write(b'\n'); break
    return rows


def evaluator(data_root=DATA_ROOT):
    # Import only code. Never call evaluate_dataset (it opens reference paths).
    path = Path(data_root) / 'tools/evaluator.py'
    if not path.exists(): path = DATA_ROOT / 'tools/evaluator.py'
    spec = importlib.util.spec_from_file_location('pipeline_official_evaluator', path)
    module = importlib.util.module_from_spec(spec)
    old = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
    finally: sys.dont_write_bytecode = old
    return module


def train_data(run_dir, data_root):
    meta = json.loads((Path(run_dir) / 'run.json').read_text())
    if meta['split'] != 'train': raise ValueError('Learning requires a train run')
    folder = Path(data_root) / 'train'
    questions = {q['id']: q for q in read(folder / 'questions.jsonl')}
    answers = {r['id']: r for r in read(folder / 'answers.jsonl')}
    if set(questions) != set(answers): raise ValueError('Train question/answer IDs differ')
    return questions, answers
