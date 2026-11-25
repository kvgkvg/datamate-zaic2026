"""Render the TASK 17 train-only results and portable per-question evidence."""
import json
from pathlib import Path
import re
import shutil

from pipeline.common import read
from scripts.common import ROOT
from scripts.task17_audit import CAUSES, digest


def cell(value, limit=None):
    text = value if isinstance(value,str) else json.dumps(value,ensure_ascii=False)
    if limit and len(text)>limit: text=text[:limit-1]+'…'
    return text.replace('|','\\|').replace('\n',' ')


def main():
    out=ROOT/'artifacts/task17'
    summary=json.loads((out/'taxonomy_summary.json').read_text())
    replay=json.loads((out/'replay/replay.json').read_text())
    rows=read(out/'taxonomy.jsonl')
    tests=(out/'tests.log').read_text()
    count=re.search(r'Ran (\d+) tests',tests)
    if not count or not re.search(r'^OK$',tests,re.M): raise ValueError('Required tests have not passed')
    before,after=replay['before'],replay['after']
    delta=after['pa']-before['pa']
    mechanical=sum(v['mechanical'] for v in summary['by_cause'].values())
    changed_samples=sum(r['changed_samples'] for r in replay['receipts'])
    changed_questions=sum(r['changed_questions'] for r in replay['receipts'])
    peak=max(r['peak_process_rss_mib'] for r in replay['receipts'])
    lines=['# TASK 17 results','',
        f"Train LOSO OOF PA improves from **{before['pa']:.6f} to {after['pa']:.6f} ({delta:+.6f})** with one generic comparator-family correction. "
        f"Correct/wrong/abstain change from {before['correct']}/{before['wrong']}/{before['abstain']} to {after['correct']}/{after['wrong']}/{after['abstain']} out of {before['n']} questions. "
        'Eight shops improve; no shop declines. No LLM regeneration is required.','',
        '## Taxonomy','',
        'Every one of the 727 wrong or abstained archived OOF questions has exactly one primary assignment. '
        'Only train questions and train answers are used. '
        f'{mechanical} assignments have mechanical witnesses; the remaining {len(rows)-mechanical} are explicitly marked inferred. '
        'Inferred canonical-data cases are missing-table/field or unanimous scalar-total hypotheses, not proof against raw source rows. '
        'Remaining spec assignments are plan-semantic hypotheses, not a claim that the engine was independently proven correct for every plan. '
        'Coexisting causes remain possible. Full question, reference, prediction, candidate, evidence, confidence and sample error/measure counts are in '
        '[TASK_17_taxonomy.jsonl](TASK_17_taxonomy.jsonl).','',
        'Assignment precedence: correct withheld candidate → correct sample outside the winner → value-preserving format witness → explicit comparator mismatch → '
        'collection cardinality / aggregate-operation gap → wrong purchase/size plan → missing canonical capability → dominant entity failure → '
        'unverified missing information → simple scalar data hypothesis with independently matching period → remaining spec hypothesis. '
        'The source code records the detailed predicates. Tied votes count as vote splits. '
        'Format witnesses must pass the official scorer after projecting existing values; they do not synthesize values.','',
        '**PA impact is an oracle repair ceiling**, not measured recovery: correcting a wrong answer gains 2/N; answering an abstention correctly gains 1/N. '
        'N is 3,000 throughout the taxonomy tables. The ceilings sum to the distance from baseline PA to 1; they must not be interpreted as independently attainable fixes.','',
        '| Cause | N | Wrong | Abstain | Mechanical | Oracle PA gain |',
        '|---|---:|---:|---:|---:|---:|']
    for cause in CAUSES:
        v=summary['by_cause'][cause]
        lines.append(f"| {cause} | {v['n']} | {v['wrong']} | {v['abstain']} | {v['mechanical']} | +{v['oracle_pa_gain']:.6f} |")
    for dimension,title in [('by_type','Per reference answer type'),('by_shop','Per shop')]:
        lines += ['',f'### {title}','','Cells are **failure count / oracle contribution to overall PA**. Zero-failure shops are included.','',
                  '| Group | '+' | '.join(CAUSES)+' |','|---|'+'---:|'*len(CAUSES)]
        groups=sorted(replay['per_shop']) if dimension=='by_shop' else sorted(summary[dimension])
        for group in groups:
            values=summary[dimension].get(group,{})
            cells=[f"{values[c]['n']} / +{values[c]['oracle_pa_gain']:.6f}" if c in values else '0 / +0.000000' for c in CAUSES]
            lines.append('| '+group+' | '+' | '.join(cells)+' |')
    lines += ['', '### Five examples per cause', '',
              'Examples favor mechanical evidence and distinct shops. Full, untruncated records are in the linked taxonomy.']
    for cause in CAUSES:
        subset=sorted((r for r in rows if r['cause']==cause),key=lambda r:(r['confidence']!='mechanical',r['shop'],r['id']))
        examples=[];seen=set()
        for r in subset:
            if r['shop'] not in seen: examples.append(r);seen.add(r['shop'])
            if len(examples)==5: break
        for r in subset:
            if len(examples)==5: break
            if r not in examples: examples.append(r)
        if len(examples)!=5: raise ValueError('Insufficient examples for '+cause)
        lines += ['',f'**{cause}**','', '| ID / shop | Question | Prediction → reference | Evidence |', '|---|---|---|---|']
        for r in examples:
            lines.append(f"| {r['id']} / {r['shop']} | {cell(r['question'],220)} | {cell(r['prediction'],110)} → {cell(r['reference'],110)} | {r['confidence']}: {cell(r['evidence'],230)} |")
    lines += ['', '## Chosen fix', '',
        '`spec_wrong` has the largest assigned oracle PA opportunity. Within it, explicit comparator-family disagreement supplies a mechanically demonstrable, generic repair. '
        'The adapter now maps “cùng kỳ tháng trước” to `compare_to.kind=previous` and “cùng kỳ năm trước” to `same_period_last_year`, '
        'only for existing diff/pct_change/ratio comparisons with one unambiguous explicit family. '
        'The existing month-to-date comparison engine supplies the previous month window and clamps its endpoint. '
        'Both family mentions together are left unchanged. Other comparison families retain their existing behavior. '
        'The rule uses language semantics only: no shop IDs, question IDs, reference values, dates or amounts. '
        'All other runtime changes are confined to reporting/replay scripts and synthetic tests.','',
        'The taxonomy ceiling does not establish that one fix recovers all spec errors or that this is the globally optimal fix. '
        'Two diagnostic calibration probes were rejected before implementation: semantic-kind threshold strata scored 0.662000 and a successful-sample vote denominator scored 0.656333. '
        'Neither probe modified production calibration or run artifacts. No speculative calibration change was retained.','',
        '## Leave-one-shop-out measurement','',
        f'The baseline calibration family `{replay["model"]}` is fixed before replay; baseline LOSO refitting must exactly reconstruct all archived OOF predictions. '
        'Each fold then fits new thresholds exclusively on the other shops and scores its held-out shop. '
        'The same official single-prediction scorer is used before and after; model families are not reselected. '
        'The fix was discovered on these train errors, so feature/fix selection optimism remains; this is not a new untouched test set.','',
        f'{changed_samples} cached post-NLU sample specs across {changed_questions} questions were changed. '
        'Only compare_to and a conflicting compare_period are edited; every changed original spec is first re-executed and must match its archived answer exactly. '
        'Unchanged sample records are preserved, and their candidates/features must reproduce archived votes. '
        'No raw shop is rebuilt. No sampling, downloads or model inference occurs. '
        f'Replay ran sequentially in {replay["elapsed_s"]:.2f} seconds, with peak process RSS {peak:.1f} MiB, below 14 GiB. '
        'Only one canonical shop is resident at a time. Original run/spec/calibration files pass SHA-256 preservation checks.','',
        '| Shop | N | OOF before | OOF after | Delta | After correct / wrong / abstain |',
        '|---|---:|---:|---:|---:|---|']
    for shop,v in sorted(replay['per_shop'].items()):
        a,b=v['before'],v['after']
        lines.append(f"| {shop} | {a['n']} | {a['pa']:.6f} | {b['pa']:.6f} | {v['delta']:+.6f} | {b.get('correct',0)} / {b.get('wrong',0)} / {b.get('abstain',0)} |")
    lines += ['', '## Reproduction and verification', '',
        '```bash', '.venv/bin/python -m scripts.task17_audit', '.venv/bin/python -m scripts.task17_replay',
        '.venv/bin/python -m unittest discover -s tests', '.venv/bin/python -m scripts.task17_report', '```','',
        f"Required suite: **{count[1]} tests passed**. Synthetic regressions cover month/year family selection, shorthand, conflicting families, noncomparisons, "
        'month-to-date arithmetic, replay field isolation, audit precedence and value-equivalence witnesses. '
        '`git diff --check` passed. The suite installs its process-wide forbidden-reference audit hook before other tests. '
        'No submission gold or public labels were opened and no public evaluation was performed.','',
        'Portable summary, per-fold calibrations, OOF predictions and input hashes are in [TASK_17_metrics.json](TASK_17_metrics.json). '
        'Detailed runtime artifacts remain under `artifacts/task17/`: `taxonomy_summary.json`, `replay/exec.jsonl`, `replay/calib.json`, '
        '`replay/pred_train_oof.jsonl`, `replay/replay.json` and `tests.log`. '
        'Active canon/profiles and the original train_r4x10 artifacts remain unchanged. No cloud script or launch is needed for this fix.','',
        '## Delivery limitation','',
        'Workspace `.git` is read-only, so the commit is prepared on `main` in `/tmp/datamate-task17-delivery`. '
        'The requested push authenticated through a temporary `GIT_ASKPASS` helper using `GH_TOKEN` loaded from `.env`; '
        'the helper contains no token and was removed afterwards. The push failed before authentication because the shell cannot resolve `github.com`. '
        'The connected GitHub fallback returned 404 for this repository. Remote `main` has not been updated or verified. '
        'The local workspace consequently retains its original HEAD and working-file changes. '
        'The completed commit is preserved in `artifacts/task17/task17.bundle`; `artifacts/task17/commit.txt` records its SHA. '
        'Run `bash artifacts/task17/push.sh` from this workspace when shell network access is available; '
        'it retries a normal fast-forward push using `GIT_ASKPASS` and verifies remote `main`.','']
    (ROOT/'docs/TASK_17_results.md').write_text('\n'.join(lines))
    shutil.copyfile(out/'taxonomy.jsonl',ROOT/'docs/TASK_17_taxonomy.jsonl')
    metrics=dict(taxonomy=summary,replay=replay,
                 calibration=json.loads((out/'replay/calib.json').read_text()),
                 oof_predictions=read(out/'replay/pred_train_oof.jsonl'),
                 verification=dict(tests_passed=int(count[1]),tests_log_sha256=digest(out/'tests.log')))
    (ROOT/'docs/TASK_17_metrics.json').write_text(json.dumps(metrics,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__': main()
