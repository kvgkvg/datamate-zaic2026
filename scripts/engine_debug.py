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


def temporal_stats(questions, samples, ranges=None):
    """Coverage over train questions; resolved agreement over stored LLM specs.

    Only questions, model periods and canonical date metadata enter this audit.
    Reference answers are used separately by the replay evaluator.
    """
    from datetime import date
    from engine.period import PeriodSpec, resolve
    from engine.repair import repair_spec
    from nlu.temporal import tag
    matched = {qid: [m for m in tag(q['question'],q['as_of_date']) if m.role=='main']
               for qid,q in questions.items()}
    covered = sum(bool(mm) for mm in matched.values())
    unique = sum(len(mm)==1 and mm[0].confidence>=.9 for mm in matched.values())
    comparable = agree = invalid = 0
    for sample in samples:
        qid = sample['question_id']
        mm = matched[qid]
        if len(mm)!=1 or mm[0].confidence<.9: continue
        q = questions[qid]
        try:
            raw = json.loads(sample['content']) if sample.get('content') else sample['spec']
            raw, _ = repair_spec(raw)
            llm = PeriodSpec.model_validate(raw['period'])
            bounds = (ranges or {}).get(q['business_id'],{})
            start = date.fromisoformat(bounds['start']) if bounds.get('start') not in (None,'None') else None
            end = date.fromisoformat(bounds['end']) if bounds.get('end') not in (None,'None') else None
            def signature(spec):
                p = resolve(spec,q['as_of_date'],start,end,DATA_ROOT/'train/calendar.csv')
                return p.start,p.end,p.hours,p.weekday
            same = signature(llm)==signature(mm[0].period)
        except Exception:
            invalid += 1
            continue
        comparable += 1
        agree += same
    return dict(train_questions=len(questions),main_matched=covered,
                coverage_pct=round(100*covered/max(1,len(questions)),2),
                unique_high_confidence_main=unique,comparable_samples=comparable,
                agreement=agree,disagreement=comparable-agree,
                agreement_pct=round(100*agree/max(1,comparable),2),
                invalid_or_unresolvable_llm_period=invalid)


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
    reasons = {kind: dict(Counter(row['execution'].get('reason_code') or
                    row['execution']['result'].get('reason_code') or 'legacy_untyped'
                    for row in outputs if row['execution']['result']['type']==kind))
               for kind in ('abstain','unanswerable')}
    (args.output_dir/'reason_codes.json').write_text(json.dumps(reasons,indent=2)+'\n')
    lines = []
    for dimension, groups in counts.items():
        lines += ['', dimension, '| Group | Correct | Wrong | Abstain |', '|---|---:|---:|---:|']
        for name, values in sorted(groups.items()):
            lines.append(f'| {name} | {values["correct"]} | {values["wrong"]} | {values["abstain"]} |')
    total = {key: sum(r[key] for r in counts['measure'].values()) for key in ('correct','wrong','abstain')}
    lines += ['', f'Total: {total}; PA={(total["correct"]-total["wrong"])/len(outputs):.6f}']
    summary = dict(samples=len(outputs),**total,PA=(total['correct']-total['wrong'])/len(outputs),reason_codes=reasons)
    (args.output_dir/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    lines += ['', 'Reason codes: '+json.dumps(reasons,ensure_ascii=False)]
    repairs = Counter(change for row in outputs for change in row['execution'].get('repairs', []))
    ranges = {row['question']['business_id']:row['execution']['data_range'] for row in outputs
              if row['execution'].get('data_range')}
    nlu = temporal_stats(questions, [row for rows in grouped.values() for row in rows], ranges)
    nlu['overrides'] = dict(Counter(change for row in outputs for change in row['execution'].get('nlu_changes', [])))
    nlu['entity_filter_additions'] = dict(Counter(change for row in outputs for change in row['execution'].get('entity_filter_additions', [])))
    dropped = Counter()
    for row in outputs:
        dropped.update(row['execution'].get('entity_mentions_dropped', {}))
        dropped.update(row['execution'].get('evidence', {}).get('entity_mentions_dropped', {}))
    nlu['entity_mentions_dropped'] = dict(dropped)
    nlu['entity_ambiguity_abstentions'] = sum(row['execution'].get('entity_filter_ambiguity',False) for row in outputs)
    (args.output_dir/'temporal.json').write_text(json.dumps(nlu,indent=2)+'\n')
    timeouts = sum('timeout' in row['execution'].get('error','').lower() for row in outputs)
    lines += ['', f'Shops: {len(grouped)}; specs: {len(outputs)}; timeouts: {timeouts}',
              f'Repaired samples: {sum(bool(row["execution"].get("repairs")) for row in outputs)}; repair actions: {sum(repairs.values())}']
    lines += ['', 'Temporal audit: '+json.dumps(nlu,ensure_ascii=False)]
    (args.output_dir/'repairs.json').write_text(json.dumps(repairs,indent=2)+'\n')
    report = '\n'.join(lines)+'\n'
    (args.output_dir/'report.md').write_text(report)
    print(report)


if __name__ == '__main__':
    main()
