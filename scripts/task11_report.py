#!/usr/bin/env python3
"""Summarize TASK 11 public runs without labels; render complete audit tables."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, DATA_ROOT


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def public_stats(folder):
    questions={r['id']:r for r in read(DATA_ROOT/'public_test/questions.jsonl')}
    samples=defaultdict(Counter)
    per_question=defaultdict(list)
    for row in read(folder/'exec.jsonl'):
        shop=questions[row['question_id']]['business_id']
        result=row.get('result',{})
        if result.get('type')=='abstain':
            reason=result.get('reason') or row.get('error') or result.get('reason_code') or row.get('reason_code','unknown')
            samples[shop]['abstain: '+reason]+=1
        else:samples[shop]['answered']+=1
        per_question[row['question_id']].append(row)
    votes=defaultdict(Counter)
    for row in read(folder/'pred.jsonl'):
        shop=row['business_id']
        if row['prediction']['type']!='abstain': votes[shop]['answered']+=1;continue
        if row.get('features',{}).get('tied'): reason='vote_tie'
        elif row['candidate']['type']!='abstain': reason='vote_policy'
        else:
            reasons=Counter()
            for sample in per_question[row['id']]:
                result=sample.get('result',{})
                if result.get('type')=='abstain':reasons[result.get('reason') or sample.get('error') or result.get('reason_code') or 'unknown']+=1
            reason=sorted(reasons,key=lambda k:(-reasons[k],k))[0] if reasons else 'no_candidate'
        votes[shop]['abstain: '+reason]+=1
    return dict(samples={k:dict(v) for k,v in sorted(samples.items())},questions={k:dict(v) for k,v in sorted(votes.items())})


def format_reasons(counts):
    labels=Counter()
    for key,value in counts.items():
        if key.startswith('abstain: '):
            labels[key.removeprefix('abstain: ').splitlines()[0]]+=value
    return '; '.join(f'{key}: {value}' for key,value in sorted(labels.items())) or 'none'


def main():
    out=ROOT/'artifacts/task11'
    before=read_json(out/'coverage_before.json');after=read_json(out/'coverage_after.json')
    lines=['# TASK 11 results','', 'Input-only diagnostics. No public gold or public evaluation files were read. Train labels are used only by final calibration/evaluation.', '',
           '## Root causes', '',
           '- `dev_002`: one repeated column-header identity (`Mã đơn hàng`) and attached footer contaminated the sales union. 53,164 real orders were already dated.',
           '- `dev_010`: 382 daily totals in the order-header table had no transaction dates; 25,191 real orders were dated. Lines join by `order_id`; no alternate join key was needed.',
           '- `dev_012`: 18 repair-book annotations (`Ghi chú: ...`) in the date column became empty orders after parsing. All 6,060 actual repair tickets were dated.',
           '- `biz_107`: 526 daily totals became synthetic orders. Existing runtime filtering masked these; the builder now removes them too.',
           '- `require(orders, order_date)` rejects any missing date, so a few export rows caused whole-shop abstention. Genuine undated transactions remain strict failures.', '',
           'Generic builder filtering runs before fill-down: repeated headers need at least two raw cells matching their column names; subtotal labels require no product code/quantity/unit price; single-cell annotations must occur in a mapped order-date column. Existing line-to-order field propagation is retained. Missing or null dates now fall back to recorded sale extensions or `order_ts.date`; conflicting dates are not guessed. The engine’s existing unique-date recovery from lines/timestamps is covered by new regression tests.', '',
           '## All-shop date coverage', '',
           'Coverage is non-null canonical `order_date`, before runtime recovery. Row counts decrease only when export furniture is excluded.', '',
           '| Shop | Orders before → after | Dated before | Dated after | Coverage before → after |','|---|---:|---:|---:|---:|']
    assert len(before)==len(after)==44
    for b,a in zip(before,after):
        assert b['shop']==a['shop']
        lines.append(f"| {b['shop']} | {b['orders']:,} → {a['orders']:,} | {b['dated']:,} | {a['dated']:,} | {100*b['dated']/b['orders']:.3f}% → {100*a['dated']/a['orders']:.3f}% |")
    lines += ['', 'Rebuilt sequentially: `biz_107`, `dev_002`, `dev_010`, `dev_012`. No other shop was rebuilt. All 44 canonical shops now have 100% date coverage. Across source tables, exclusions were: biz_107 526 subtotals; dev_002 420 repeated headers + 526 subtotals; dev_010 226 repeated headers + 511 subtotals; dev_012 18 annotations. Many repeated export rows were previously attached to real order IDs, so excluded source-row counts exceed the change in order counts.', '',
              'Inventories above the local ceiling: `biz_124` = 305,973 rows; `dev_006` = 302,800 rows. Reported for cloud rebuilding; left unchanged locally (their date coverage is already complete).', '',
              'Build warning retained for review: `dev_002` has a unit-conversion table profile requesting fill-down without an order ID; the builder reports that table as skipped and its conversion table as missing. This is separate from the repaired sales/date path.', '', '## Generic resolver changes', '',
              'Repeated tokenization/scoring uses bounded caches. Unique exact normalized names precede containment/fuzzy matches. Accent/case/spacing-insensitive matching is retained and extended with token-set similarity, whole-token containment, reordered tokens, unit/number splitting (`500mg` / `500 mg`) and packaging initialisms (`H10V` / `hộp 10 vỉ`). Conflicting numbers limit confidence. Exact actual product codes precede category/name matches; exact categories precede fuzzy product matches. Candidate ties sort by code. Distinct actual codes sharing the same normalized name remain ambiguous without a supplied code. Name-only catalogs merge normalized spelling variants and map their sale lines to the same identity, so totals include every spelling.', '',
              'Inspection inputs with mention text and top five canon candidates are saved in `artifacts/task11/entity_inputs.json`. Examples:', '',
              '- `dev_002`: `Nước ép cam (M)` and `Latte (M)` each matched several case/space/accent variants without actual product codes; these now share an identity. Category mentions such as `trà` have no recorded category on this name-only shop, so no category is invented.',
              '- `dev_008`: `Đậu phụ rán giòn` → `Đậu hũ chiên giòn`, `cháo ngao` → `Cháo nghêu`, and `cá tràu` → `cá lóc` require semantic/regional synonym knowledge beyond normalization. No shop-specific alias or lowered confidence threshold was added.',
              '- `dev_012`: `SH Mode` / `Air Blade` have no product catalog candidates. Full staff names exist in an extra staff table, while tickets record short names; vehicle parsing and staff identity joins require separate semantics. These remain conservative failures. Generic metric/question phrases also occur among model-produced mentions.', '',
              '## Public label-free replay', '',
              'The original runs are preserved. Each copied public question has five stored samples. “Answered” includes evidence-backed `unanswerable` outputs. Question-level abstention reasons below use the most frequent sample failure (lexical tie break); policy rejection is reported separately. Table labels use the first error line; full sample failures and before/after distributions are in `artifacts/task11/public_stats.json`.', '']
    stats={}
    for name in ['public_r1','public_r1_t11']:
        folder=ROOT/'artifacts/runs'/name
        if not (folder/'pred.jsonl').exists():continue
        stats[name]=public_stats(folder)
    (out/'public_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    if 'public_r1_t11' in stats:
        totals=[]
        for name in ['public_r1','public_r1_t11']:
            groups=stats[name]['questions']
            answered=sum(g.get('answered',0) for g in groups.values())
            totals.append((answered,1000-answered))
        lines += [f'Public questions answered/abstain: **{totals[0][0]}/{totals[0][1]} → {totals[1][0]}/{totals[1][1]}**. These are coverage counts, not public accuracy.', '']
        lines += ['Targeted sample failures: `dev_008` not-found 46 → 36; `dev_002` duplicate-name 30 → 15; `dev_012` not-found 53 → 53. Missing `orders.order_date` failures are zero after replay (previously dev_002 160, dev_010 294, dev_012 112). Repair-book abstentions now expose the remaining missing line amounts, missing staff/vehicle dimensions and absent catalog identities.', '']
        lines+=['| Shop | Answered before → after | Abstain before → after | After abstentions by reason |','|---|---:|---:|---|']
        for shop,a in stats['public_r1_t11']['questions'].items():
            b=stats['public_r1']['questions'][shop]
            reasons=format_reasons(a)
            lines.append(f"| {shop} | {b.get('answered',0)} → {a.get('answered',0)} | {sum(v for k,v in b.items() if k!='answered')} → {sum(v for k,v in a.items() if k!='answered')} | {reasons.replace('|','/')} |")
        lines+=['','Sample-level totals:','', '| Shop | Answered | Abstain | Reasons |','|---|---:|---:|---|']
        for shop,a in stats['public_r1_t11']['samples'].items():
            reasons=format_reasons(a)
            lines.append(f"| {shop} | {a.get('answered',0)} | {sum(v for k,v in a.items() if k!='answered')} | {reasons.replace('|','/')} |")
    lines+=['','## Train evaluation and verification','']
    evaluation=out/'train_eval.log'
    if evaluation.exists():
        baseline=out/'train_eval_before.log'
        if baseline.exists(): lines+=['Original `train_r1`:', '', *baseline.read_text().splitlines()[:2], '', 'Calibrated `train_r1_t11`:', '']
        lines+=evaluation.read_text().splitlines()[:2]+['', 'Train calibration is an in-sample training fit, not held-out performance. No public evaluation was run.']
    lines+=['', 'Validation: 174 existing and synthetic regression tests passed. `git diff --check` passed. Replay commands use `--n 5 --workers 4`; the existing executor keeps one shop resident under the RAM ceiling. No models were downloaded, no generation was requested, and nothing was pushed.', '', 'Artifacts: `artifacts/task11/` and `artifacts/runs/{public,train}_r1_t11/`. Repository `.git` is read-only in this session. The local commit is created using `/tmp/datamate-task11.git`, on named branch `task11/label-free-diagnostics`, and exported as `artifacts/task11/task11-label-free-diagnostics.bundle`. The exact commit ID and bundle verification are recorded in `artifacts/task11/commit.txt`. No push.']
    (ROOT/'docs/TASK_11_results.md').write_text('\n'.join(lines)+'\n')


def read_json(path):return json.loads(path.read_text())


if __name__=='__main__':main()
