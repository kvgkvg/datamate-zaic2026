#!/usr/bin/env python3
"""Join traces, evaluation diagnostics and question clusters; never open references."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, DATA_ROOT, read_jsonl
from scripts.question_stats import cluster_question


def table(title, groups):
    lines = [f'## {title}', '', '| Group | N | Correct | Wrong | Abstain | PA |',
             '|---|---:|---:|---:|---:|---:|']
    for group, counts in sorted(groups.items()):
        n = sum(counts.values())
        pa = (counts['correct'] - counts['wrong']) / n if n else 0
        name = str(group).replace('|', '\\|').replace('\n', ' ')
        lines.append(f'| {name} | {n} | {counts["correct"]} | {counts["wrong"]} | {counts["abstain"]} | {pa:.6f} |')
    return lines + ['']


def analyze(run_dir, data_root=DATA_ROOT, eval_dir=None):
    run_dir, data_root = Path(run_dir), Path(data_root)
    eval_dir = Path(eval_dir) if eval_dir else ROOT / 'artifacts/eval'
    trace_path = run_dir / 'trace.jsonl'
    traces = read_jsonl(trace_path) if trace_path.exists() else {}
    groups = {name: defaultdict(Counter) for name in ('Per split', 'Per cluster', 'Per answer type', 'Per shop', 'Per error category')}
    exceptions, joined = Counter(), []
    for split in ('train', 'public'):
        predictions = run_dir / f'{split}_pred.jsonl'
        if not predictions.exists():
            continue
        scores_path = eval_dir / f'{split}_pred_scores.jsonl'
        errors_path = eval_dir / f'{split}_pred_errors.jsonl'
        if not scores_path.exists() or not errors_path.exists():
            raise FileNotFoundError(f'Run scripts/eval.py --pred {predictions} --split {split} first')
        scores, errors = read_jsonl(scores_path), read_jsonl(errors_path)
        questions = read_jsonl(data_root / ('train' if split == 'train' else 'public_test') / 'questions.jsonl')
        if set(scores) != set(questions):
            raise ValueError(f'{split}: evaluation and question IDs differ')
        wrong_ids = {qid for qid, score in scores.items() if score['score'] == -1}
        if wrong_ids != set(errors):
            raise ValueError(f'{split}: eval errors and scores disagree')
        for qid, question in questions.items():
            record, trace = scores[qid], traces.get(qid, {})
            outcome = {1: 'correct', -1: 'wrong', 0: 'abstain'}[record['score']]
            category = trace.get('error_category') or 'none'
            cluster = cluster_question(question['question'])
            for name, key in (('Per split', split), ('Per cluster', cluster),
                              ('Per answer type', record['answer_type']), ('Per shop', question['business_id']),
                              ('Per error category', category)):
                groups[name][key][outcome] += 1
            if trace.get('exception_type'):
                exceptions[trace['exception_type']] += 1
            joined.append(dict(id=qid, cluster=cluster, outcome=outcome, error_category=category,
                               eval_error=errors.get(qid), trace=trace))
    if not joined:
        raise ValueError(f'No train_pred.jsonl or public_pred.jsonl in {run_dir}')
    lines = ['# PoT baseline run analysis', '',
             'PA = (correct - wrong) / N. Answer types come from evaluation score records; '
             'question clusters use the existing ordered regex rules. Exceptions and format failures abstain.', '']
    for title, counts in groups.items():
        lines += table(title, counts)
    lines += ['## Top exception types', '', '| Exception | Count |', '|---|---:|']
    lines += [f'| {name} | {n} |' for name, n in exceptions.most_common(20)] or ['| None | 0 |']
    lines += ['', '## Wrong-answer diagnostics', '']
    for item in (row for row in joined if row['outcome'] == 'wrong'):
        trace, error = item['trace'], item['eval_error']
        lines.append(f'- `{item["id"]}`: {item["cluster"]}; predicted type '
                     f'`{(error.get("pred") or {}).get("type")}`; expected type `{error["ref"]["type"]}`; '
                     f'executor category `{trace.get("error_category") or "none"}`.')
    report = '\n'.join(lines) + '\n'
    (run_dir / 'report.md').write_text(report, encoding='utf-8')
    print(report)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', type=Path)
    parser.add_argument('--data-root', type=Path, default=DATA_ROOT)
    parser.add_argument('--eval-dir', type=Path)
    args = parser.parse_args()
    analyze(args.run_dir, args.data_root, args.eval_dir)


if __name__ == '__main__':
    main()
