"""Rebuild one canonical correct exemplar per train question across stored runs."""
import argparse
from collections import Counter
import json
from pathlib import Path
from engine.query import QuerySpec
from engine.repair import repair_spec
from pipeline.common import read, write, train_data, evaluator
from scripts.common import ROOT, DATA_ROOT


def constructs(spec):
    result = []
    if spec['output']['type'] == 'list':
        result += [key for key in ('outputs','series') if spec.get(key)]
    if spec['output']['type'] == 'percent' and spec.get('compare_to'):
        result.append('compare_to_percent')
    return result or ['other']


def build(runs, out, data_root=DATA_ROOT):
    bank, priorities = {}, {}
    score = evaluator(data_root).score_single_prediction
    for index, run in enumerate(map(Path, runs)):
        questions, answers = train_data(run, data_root)  # Reject public inputs.
        for row in read(run/'exec.jsonl'):
            qid = row['question_id']
            if qid not in questions: raise ValueError('Execution is not in train')
            if row.get('error') or row.get('result',{}).get('type') == 'abstain': continue
            if score(row['result'], answers[qid]) != 1: continue
            raw = row.get('spec')
            if raw is None: continue
            try:
                canonical, _ = repair_spec(raw)
                spec = QuerySpec.model_validate(canonical).model_dump(mode='json')
                original = QuerySpec.model_validate(raw).model_dump(mode='json')
            except ValueError:
                continue
            # A stored correct result only certifies the plan actually executed.
            # Never carry a stale label match across a semantic repair.
            if spec != original: continue
            kinds = constructs(spec)
            preferred = index == 0 and kinds != ['other']
            priority = (0 if preferred else 2 if index == 0 else 1, index)
            if qid in bank and priorities[qid] <= priority: continue
            q = questions[qid]
            bank[qid] = dict(id=qid, split='train', business_id=q['business_id'],
                question=q['question'], as_of=q['as_of_date'], spec=spec,
                provenance=str(run.resolve()), sample_id=row['id'], constructs=kinds)
            priorities[qid] = priority
    rows = [bank[qid] for qid in sorted(bank)]
    write(out, rows)
    stats = dict(questions=len(rows), constructs=dict(Counter(k for row in rows for k in row['constructs'])),
                 runs=dict(Counter(Path(row['provenance']).name for row in rows)))
    Path(out).with_suffix('.counts.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, action='append', help='First run is the repaired round; subsequent runs are fallbacks')
    parser.add_argument('--out', type=Path, default=ROOT/'artifacts/exemplars/bank_v2.jsonl')
    parser.add_argument('--data-root', type=Path, default=DATA_ROOT)
    args = parser.parse_args()
    runs = args.run or [ROOT/'artifacts/runs'/name for name in
        ('train_r3_t14','train_r2_t13','train_r2_t12','train_r1_t11','train_r1')]
    build(runs, args.out, args.data_root)


if __name__ == '__main__': main()
