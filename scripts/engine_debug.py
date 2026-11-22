#!/usr/bin/env python3
"""Re-execute stored specs locally, one shop at a time; train evaluation only."""
import argparse
from collections import defaultdict, Counter
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, DATA_ROOT
from pipeline.common import read, write, evaluator
from pipeline.execution import isolated_shop


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--shops', help='Comma-separated shop IDs (default: every train shop)')
    parser.add_argument('--output-dir', type=Path, default=ROOT/'artifacts/debug')
    parser.add_argument('--timeout', type=float, default=20)
    args = parser.parse_args()
    questions = {r['id']: r for r in read(DATA_ROOT/'train/questions.jsonl')}
    gold = {r['id']: r for r in read(DATA_ROOT/'train/answers.jsonl')}
    score = evaluator().score_single_prediction
    grouped = defaultdict(list)
    for row in read(args.run/'specs.jsonl'):
        shop = questions[row['question_id']]['business_id']
        if args.shops is None or shop in args.shops.split(','):
            grouped[shop].append(row)
    if not grouped: parser.error('No matching train specs')
    counts = {key: defaultdict(lambda: dict(correct=0, wrong=0, abstain=0))
              for key in ('measure', 'answer_type')}
    errors, outputs = defaultdict(list), []
    started = time.monotonic()
    for shop, samples in sorted(grouped.items()):
        qq = {r['question_id']: questions[r['question_id']] for r in samples}
        task = (shop, samples, qq, str(ROOT/'artifacts/canon'),
                str(ROOT/'artifacts/profiles'), str(DATA_ROOT/'train/calendar.csv'))
        for row, result in zip(samples, isolated_shop(task, args.timeout)):
            qid = row['question_id']
            try: raw = row.get('spec') or json.loads(row.get('content', '{}'))
            except ValueError: raw = {}
            measure = raw.get('measure', 'invalid')
            prediction = result['result']
            outcome = {1:'correct', -1:'wrong', 0:'abstain'}[score(prediction, gold[qid])]
            counts['measure'][measure][outcome] += 1
            counts['answer_type'][gold[qid]['type']][outcome] += 1
            item = dict(question=questions[qid], spec=raw, execution=result,
                        gold=gold[qid], outcome=outcome)
            outputs.append(item)
            if outcome == 'wrong': errors[measure].append(item)
        print(f'{shop}: {len(samples)} specs; elapsed {time.monotonic()-started:.1f}s', flush=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for old in args.output_dir.glob('*.jsonl'): old.unlink()
    for measure, rows in errors.items():
        safe = ''.join(c for c in measure if c.isalnum() or c == '_') or 'invalid'
        write(args.output_dir/f'{safe}.jsonl', rows)
    write(args.output_dir/'results.jsonl', outputs)
    (args.output_dir/'counts.json').write_text(json.dumps(counts, indent=2)+'\n')
    lines = []
    for dimension, groups in counts.items():
        lines += ['', dimension, '| Group | Correct | Wrong | Abstain |', '|---|---:|---:|---:|']
        for name, values in sorted(groups.items()):
            lines.append(f'| {name} | {values["correct"]} | {values["wrong"]} | {values["abstain"]} |')
    total = {key: sum(r[key] for r in counts['measure'].values()) for key in ('correct','wrong','abstain')}
    lines += ['', f'Total: {total}; PA={(total["correct"]-total["wrong"])/len(outputs):.6f}']
    repairs = Counter(change for row in outputs for change in row['execution'].get('repairs', []))
    timeouts = sum('timeout' in row['execution'].get('error','').lower() for row in outputs)
    lines += ['', f'Shops: {len(grouped)}; specs: {len(outputs)}; timeouts: {timeouts}',
              f'Repaired samples: {sum(bool(row["execution"].get("repairs")) for row in outputs)}; repair actions: {sum(repairs.values())}']
    (args.output_dir/'repairs.json').write_text(json.dumps(repairs,indent=2)+'\n')
    report = '\n'.join(lines)+'\n'
    (args.output_dir/'report.md').write_text(report)
    print(report)


if __name__ == '__main__':
    main()
