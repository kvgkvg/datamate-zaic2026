#!/usr/bin/env python3
"""Evaluation-only access to references, using the unmodified official scorer."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, DATA_ROOT, read_jsonl
sys.path.insert(0, str(DATA_ROOT / 'tools'))
# The official scorer lives in the read-only parent data tree. Suppress its
# implicit __pycache__ write as well as all explicit writes outside this repo.
_previous_bytecode_setting = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    from evaluator import evaluate_dataset, score_single_prediction
finally:
    sys.dont_write_bytecode = _previous_bytecode_setting


def print_table(title, rows):
    print(f'\n{title}')
    print('| Group | N | Correct | Wrong | Abstain | PA |')
    print('|---|---:|---:|---:|---:|---:|')
    for group, counts in sorted(rows.items()):
        n = counts['total']
        pa = (counts['correct'] - counts['wrong']) / n if n else 0
        print(f'| {group} | {n} | {counts["correct"]} | {counts["wrong"]} | {counts["abstain"]} | {pa:.6f} |')


def evaluate(pred_path, split, data_root=DATA_ROOT, destination=None):
    started = perf_counter()
    source_split = 'train' if split == 'train' else 'public_test'
    data_root = Path(data_root)
    reference_path = data_root / ('train/answers.jsonl' if split == 'train' else 'submission_gold.jsonl')
    refs = read_jsonl(reference_path)
    predictions = read_jsonl(pred_path)
    questions = read_jsonl(data_root / source_split / 'questions.jsonl')
    if set(refs) != set(questions):
        raise ValueError('Reference and question IDs do not match')
    metrics = evaluate_dataset(predictions, str(reference_path))
    by_business = defaultdict(lambda: dict(total=0, correct=0, wrong=0, abstain=0))
    errors, scores = [], []
    for qid, ref in refs.items():
        pred = predictions.get(qid)
        score = score_single_prediction(pred, ref)
        q = questions[qid]
        counts = by_business[q['business_id']]
        counts['total'] += 1
        counts[{1: 'correct', -1: 'wrong', 0: 'abstain'}[score]] += 1
        scores.append({'id': qid, 'split': split, 'business_id': q['business_id'],
                       'answer_type': ref['type'], 'score': score})
        if score == -1:
            errors.append({'id': qid, 'business_id': q['business_id'], 'question': q['question'],
                           'as_of_date': q.get('as_of_date'), 'pred': pred, 'ref': ref})
    destination = Path(destination) if destination else ROOT / 'artifacts/eval'
    destination.mkdir(parents=True, exist_ok=True)
    error_path = destination / f'{Path(pred_path).stem}_errors.jsonl'
    error_path.write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in errors), encoding='utf-8')
    score_path = destination / f'{Path(pred_path).stem}_scores.jsonl'
    score_path.write_text(''.join(json.dumps(s, ensure_ascii=False) + '\n' for s in scores), encoding='utf-8')
    print(f'PA = {metrics["penalized_accuracy"]}')
    print(f'N = {metrics["total_questions"]}; correct = {metrics["correct"]}; '
          f'wrong = {metrics["wrong"]}; abstain = {metrics["abstain"]}')
    print_table('Per type', metrics['per_type_stats'])
    print_table('Per business', by_business)
    print(f'\nErrors: {error_path} ({len(errors)} wrong items)')
    print(f'Scores: {score_path}')
    extra = len(set(predictions) - set(refs))
    if extra:
        print(f'Ignored predictions with unknown IDs: {extra}')
    print(f'Runtime: {perf_counter() - started:.3f}s')
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pred', required=True, type=Path)
    parser.add_argument('--split', required=True, choices=('train', 'public'))
    parser.add_argument('--data-root', type=Path, default=DATA_ROOT)
    parser.add_argument('--output-dir', type=Path)
    args = parser.parse_args()
    evaluate(args.pred, args.split, args.data_root, args.output_dir)


if __name__ == '__main__':
    main()
