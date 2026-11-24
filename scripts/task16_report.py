"""Train-only before/after scores, convention triage and label-free public stats."""
from collections import Counter,defaultdict
import hashlib
import json
import re
from pathlib import Path
from pipeline.common import read,train_data,evaluator
from scripts.common import ROOT,DATA_ROOT
from scripts.task16_audit import PROXIES,touches

OUT=ROOT/'artifacts/task16'


def dump(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    final_hashes=json.loads((OUT/'final_source_hashes.json').read_text())
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in final_hashes.items())
    test_log=(OUT/'tests.log').read_text()
    assert re.search(r'^OK$',test_log,re.M) and not re.search(r'^FAILED',test_log,re.M)
    test_count=re.search(r'Ran (\d+) tests in ([\d.]+)s',test_log).group(1)
    train=ROOT/'artifacts/runs/train_r4x10_t16'
    questions,answers=train_data(train,DATA_ROOT);score=evaluator().score_single_prediction
    def stats(rows, shop=None):
        selected=[p for p in rows if shop is None or questions[p['id']]['business_id']==shop]
        rewards=[score(p,answers[p['id']]) for p in selected]
        return dict(n=len(selected),pa=sum(rewards)/max(1,len(selected)),correct=rewards.count(1),wrong=rewards.count(-1),abstain=rewards.count(0))
    before=read(ROOT/'artifacts/runs/train_r4x10/pred_train_oof.jsonl')
    after=read(train/'pred_train_oof.jsonl')
    train_stats=dict(before=stats(before),after=stats(after),proxies={s:dict(before=stats(before,s),after=stats(after,s)) for s in PROXIES})
    dump('train_stats.json',train_stats)
    audit=json.loads((OUT/'proxy_audit.json').read_text())
    predictions={p['id']:p for p in after}
    for row in audit:
        row['after']=predictions[row['id']]
        reward=score(row['after'],answers[row['id']])
        row['after_status']='correct' if reward==1 else 'wrong' if reward==-1 else 'abstain'
    # Count the same evidence classes for newly wrong/abstained questions too.
    evidence=json.loads((OUT/'convention_audit.json').read_text())
    classes=defaultdict(set)
    for row in evidence:
        for c in row['conventions']:
            if c['baseline_status'] in ('partial','ignored'): classes[row['shop']].add(c['convention'])
    executions=defaultdict(list)
    # Specs are unchanged: keep the same baseline evidence classes even if a
    # re-execution times out before emitting its parsed spec.
    for r in read(ROOT/'artifacts/runs/train_r4x10/exec.jsonl'):executions[r['question_id']].append(r.get('spec',{}))
    counts={}
    for label,rows in [('before',before),('after',after)]:
        counts[label]={s:Counter() for s in PROXIES}
        for p in rows:
            q=questions[p['id']];s=q['business_id']
            if s not in PROXIES or score(p,answers[p['id']])==1:continue
            for c in classes[s]:
                if touches(c,q['question'],executions[p['id']]):counts[label][s][c]+=1
    dump('proxy_audit.json',audit);dump('proxy_convention_counts.json',counts)
    public={}
    qpub={q['id']:q for q in read(DATA_ROOT/'public_test/questions.jsonl')}
    old={p['id']:p for p in read(ROOT/'artifacts/runs/public_r4x10/pred_public.jsonl')}
    for p in read(ROOT/'artifacts/runs/public_r4x10_t16/pred_public.jsonl'):
        s=qpub[p['id']]['business_id'];r=public.setdefault(s,dict(answered=0,abstain=0,changed=0,n=0))
        r['n']+=1;r['abstain' if p['type']=='abstain' else 'answered']+=1
        r['changed']+=({k:v for k,v in p.items() if k not in ('id','business_id')} != {k:v for k,v in old[p['id']].items() if k not in ('id','business_id')})
    dump('public_stats.json',public)
    verification={}
    plan=json.loads((OUT/'replay_plan.json').read_text())
    for split in ('train','public'):
        src=ROOT/f'artifacts/runs/{split}_r4x10';dest=ROOT/f'artifacts/runs/{split}_r4x10_t16'
        specs=read(dest/'specs.jsonl');execs=read(dest/'exec.jsonl')
        assert src.joinpath('specs.jsonl').read_bytes()==dest.joinpath('specs.jsonl').read_bytes()
        assert len(execs)==len(specs)==len({r['id'] for r in execs})
        assert {r['id'] for r in specs}=={r['id'] for r in execs}
        baseline={r['id']:r for r in read(src/'exec.jsonl')}
        from scripts.task16_replay import cost_dependency
        affected={r['id'] for r in specs if cost_dependency(r.get('spec',{}))}
        affected.update(r['id'] for r in baseline.values() if cost_dependency(r.get('spec',{})))
        assert all(r['result']==baseline[r['id']]['result'] for r in execs if r['id'] not in affected)
        assert all(not r.get('quality',{}).get('convention_dependency',False) for r in execs)
        verification[split]=dict(samples=len(execs),unique_ids=True,specs_identical=True,
            specs_sha256=hashlib.sha256((dest/'specs.jsonl').read_bytes()).hexdigest(),
            reexecuted=len(affected),reused=len(execs)-len(affected),unaffected_answers_identical=True,
            changed_sample_answers=sum(r['result']!=baseline[r['id']]['result'] for r in execs),
            errors=dict(Counter(r['error'] for r in execs if r.get('error') and r['id'] in affected)))
    dump('verification.json',verification)
    cal=json.loads((train/'calib.json').read_text())
    lines=['# TASK 16 results','',
        'Local implementation and cached-profile replay are complete. Cloud convention profiling is the next required step; it was prepared and was not launched. No local model was downloaded or run. The TASK 16 audit/replays use train labels and label-free public inputs. A pre-existing unit-test violation of the public-reference boundary was discovered and corrected; see the incident section below.','',
        '## Implementation','',
        '- Added validated, cached profiler stage F for column grains, row kinds and invoice inheritance, abbreviation/nickname joins, multi-value cells, composite fields and adjustment links. Missing/null convention sections preserve deterministic legacy behavior. The profiler receives README, headers, sample values, mappings and stable extra-column names; invalid references/regexes and stale mappings are rejected.',
        '- Canon applies row-kind rules before header reduction, inherits missing values from goods anywhere in the invoice, drops declared furniture, resolves aliases with categories while retaining ambiguity, extracts composite parts, and applies gross adjustments once. Already-net targets are preserved. Repeated order/ticket amounts retain grouping keys through persistence; declared amounts are protected from legacy arithmetic repair.',
        '- Engine aggregates repeated measures once per declared key, rejects conflicting repeated amounts and unallocated product attribution, excludes non-goods from quantity/cost/product measures, and retains fees/adjustments in invoice revenue. service_count and existing other_tables count explode declared jobs; ticket money stays intact. Explicit equal allocation is supported by the cell helper; unspecified allocation raises instead of guessing.',
        '- Applied conventions are recorded in canonical diagnostics, answer evidence and query quality. Added convention_dependency calibration candidate; existing candidates win ties. QuerySpec needs no new construct: existing measure, params.field, filters and grouping suffice. Specs were reused byte-for-byte. No spec generation was performed.','',
        '## Convention audit','',
        'All 44 READMEs are conservatively extracted in [the evidence inventory](TASK_16_convention_audit.md), backed by artifacts/task16/convention_audit.json. Column descriptions are retained as a superset of convention sentences. The train proxy wrong/abstain audit is artifacts/task16/proxy_audit.json, with question, prediction, generated measures, executor errors and README line evidence. Counts are multi-label static triage: touching a partially/ignored convention is a hypothesis, not proof that the convention caused the error. Many train proxy grains and returns are already partly implemented; no shop-specific profile patch was applied.','',
        'The labeled proxy READMEs do not provide alias/job/composite/trade-in interventions equivalent to the unusual public ledgers. Synthetic tests exercise those semantics, but their real-shop effect remains unmeasured until cloud profiles are collected.','',
        '## Train LOSO OOF PA','',
        f"Overall: **{train_stats['before']['pa']:.6f} → {train_stats['after']['pa']:.6f}**, delta {train_stats['after']['pa']-train_stats['before']['pa']:+.6f}. Correct/wrong/abstain after: {train_stats['after']['correct']}/{train_stats['after']['wrong']}/{train_stats['after']['abstain']} of {train_stats['after']['n']}.",'',
        '| Proxy | Before PA | After PA | Delta |','|---|---:|---:|---:|']
    for s,r in train_stats['proxies'].items(): lines.append(f"| {s} | {r['before']['pa']:.6f} | {r['after']['pa']:.6f} | {r['after']['pa']-r['before']['pa']:+.6f} |")
    lines+=['',f"Selected calibration: **{cal['model']}**. Candidate OOF PA: `{json.dumps(cal['candidate_oof_pa'],sort_keys=True)}`. convention_dependency is selected only if it strictly improves over existing candidates. Threshold folds exclude each target shop; model selection on pooled OOF retains selection optimism.",'',
        '## Per-convention wrong/abstain counts','',
        'These are multi-label question-touch counts, including newly wrong/abstained questions. They measure remaining exposure, not confirmed causal failures. Full per-shop counts: artifacts/task16/proxy_convention_counts.json.','',
        '| Convention | Before | After |','|---|---:|---:|']
    totals={label:sum((Counter(r) for r in shops.values()),Counter()) for label,shops in counts.items()}
    for c in sorted(set(totals['before'])|set(totals['after'])|{'grain','row_kinds','alias_tables','multi_value_columns','composite_columns','adjustment_links'}):lines.append(f"| {c} | {totals['before'][c]} | {totals['after'][c]} |")
    lines+=['','## Public label-free statistics','',
        '| Shop | Answered | Abstain | Answers changed vs r4x10 |','|---|---:|---:|---:|']
    for s,r in sorted(public.items()):lines.append(f"| {s} | {r['answered']} | {r['abstain']} | {r['changed']} |")
    lines+=['','## Replay and bounds','',
        'Replay destinations are artifacts/runs/train_r4x10_t16 and public_r4x10_t16. scripts/task16_replay.py invokes pipeline.run exec/vote with --n 10 --workers 1 and train --leave-shop-out, then fits train LOSO calibration before public vote. This is an incremental replay: all legacy profiles have empty convention sections, so convention operations are identity operations. Samples depending on cogs/gross_profit/net_profit are re-executed for the goods-only cost correction; compatible remaining executions are carried forward with convention features refreshed. This does not claim a full fresh execution of every sample.',
        f"Train: {verification['train']['reexecuted']} re-executed / {verification['train']['reused']} reused. Public: {verification['public']['reexecuted']} re-executed / {verification['public']['reused']} reused. Integrity assertions cover complete unique IDs, byte-identical specs, unchanged carried-forward answers and absence of hand-authored convention profiles. See artifacts/task16/verification.json and replay_plan.json.",
        'Final code refinements were checked against cached-profile inputs in artifacts/task16/compatibility.json: no canonical snapshot has convention metadata/row_kind, no stored spec names service_count, and no cost-dependent sample supplies unit parameters. This establishes that those refinements cannot change replayed answer values. Launch-time source hashes and final delivered source hashes are recorded separately in source_hashes.json and final_source_hashes.json. The replay was not repeated merely to refresh evidence-only code.',
        'No small-shop canonical snapshot needs rebuilding before new profiles: absent convention sections are a no-op and no small table was skipped for the corrected datetime-assignment failure. Canonical tables are unchanged. Shops over 300k raw rows remain cloud rebuilds: '+', '.join(f"**{s} ({n:,})**" for s,n in plan['cloud_rebuilds'].items())+'. Rebuild only profiles changed by stage F, one shop at a time; rebuild the two large shops in cloud.',
        '', '## Unit-test data-boundary incident', '',
        'The initial required full-suite runs executed the existing test_foundation evaluator-wiring test, which opened the real submission_gold.jsonl and invoked public evaluation on a deliberately invalid synthetic prediction. This violated the requested boundary. It was discovered during source review, not from inspecting reference values. No reference values or test evaluation results were used to implement conventions, classify proxy errors, calibrate train, or compute public replay statistics. The generated artifacts/eval/wrong_errors.jsonl and wrong_scores.jsonl were removed without inspecting their contents.',
        'Replaced that test with a self-contained synthetic train fixture. The pre-existing PoT test also used a synthetic file with the prohibited filename; its evaluation now uses a separate synthetic train fixture. Added tests/test_00_data_boundary.py, which installs a process-wide audit hook before full-suite discovery and rejects every open of the prohibited filename. The final full-suite verification runs under this guard. The original no-read/no-public-eval constraint was therefore not fully met during the initial unit-test runs; this report does not claim otherwise.',
        '','## Cloud handoff — ready for Claude','',
        'Prepared requests: artifacts/profiler/F/requests.jsonl; upload batch: artifacts/profiler/F/batch/. Claude should launch against the existing cloud vLLM Qwen3-14B server (served model qwen3-14b); no local server or model is needed. Commands below are prepared, not executed:','',
        '```bash',
        '# From this checkout, upload prompts and launch the existing cloud runner:',
        '.venv/bin/python -m canon.run stage F --launch --remote-dir /marimo/work/shop_profiler_task16',
        '# After the GPU job finishes, collect and validate cached profiles:',
        '.venv/bin/python -m canon.run stage F --collect --pull',
        '# On cloud, rebuild changed profiles, including the >300k-row shops:',
        '# python -m canon.run stage build --shops <comma-separated changed shop IDs>',
        '```','',
        'The launcher uses llm.remote_runner with model qwen3-14b and the existing vLLM endpoint. Preserve the current profiles/canonical snapshots before collection for changed-profile comparison. After collection, perform a fresh execution replay in new run directories with the same specs, --n 10 --workers 1 and train --leave-shop-out, recalibrate train, then vote public using that calibration. The guarded incremental replay intentionally refuses nonempty stage-F profiles.','',
        '## Verification, timing and delivery','',
        f'Full suite command: `.venv/bin/python -m unittest discover -s tests`. **{test_count} tests passed** under the public-gold audit guard. Log: artifacts/task16/tests.log. Tests include only synthetic hand-checked convention profiles; none were installed as runtime overrides. `git diff --check` passed.',
        'Estimates were announced before work: inspection 5–10 min; implementation initially 20–40 min, refined after reading to implementation/audit 45–75 min; sequential rebuild/replay initially 60–80 min, narrowed to incremental replay 10–20 min. At the 20-minute check, public execution was still running; the remaining estimate was revised once by 10 minutes and inspected at that deadline. Final verification/packaging was estimated at 10–15 min, with report/bundle work narrowed to 2–3 min. No periodic replay polling was used. Measured replay elapsed: '+str(round(json.loads((OUT/'replay_elapsed.json').read_text())['elapsed_s'],2))+' s.',
        'Delivery: artifacts/task16/task16.bundle (created in a temporary writable Git repository; workspace .git remains untouched). Code, tests, scripts and report documents are bundled; ignored execution/audit artifacts remain in this workspace. Bundle verification and commit are recorded in artifacts/task16/commit.txt.','']
    (ROOT/'docs/TASK_16_results.md').write_text('\n'.join(lines).rstrip()+'\n')


if __name__=='__main__':main()
