"""Summarize isolated Task 16c experiments without public scoring."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from scripts.common import ROOT

OUT=ROOT/'artifacts/task16c'


def load(name):return json.loads((OUT/name).read_text())


def main():
    diagnosis=load('diagnosis.json');ablations=load('ablation_results.json')
    gate=load('gate_results.json');selection=load('selection.json')
    totals=Counter();reasons=Counter()
    for path in (OUT/'gate_decisions').glob('*.json'):
        for d in json.loads(path.read_text()):
            totals[(d['section'],d['accepted'])]+=1
            if not d['accepted']:reasons[d['reason']]+=1
    before=load('active_before.json')
    after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for root in ['artifacts/profiles','artifacts/canon']
           for p in sorted((ROOT/root).rglob('*')) if p.is_file()}
    # Input hashes use workspace-relative paths.
    after={str(Path(p).relative_to(ROOT)):h for p,h in after.items()}
    assert before==after,'Active artifacts changed'
    tests=(OUT/'tests.log').read_text();assert re.search(r'^OK$',tests,re.M)
    count=re.search(r'Ran (\d+) tests',tests)[1]
    assert selection['final_pa'] >= .667
    assert not (OUT/'cloud/profiler/F/responses.job.json').exists()
    specs_hash=hashlib.sha256((ROOT/'artifacts/runs/train_r4x10_t16_cachedprof/specs.jsonl').read_bytes()).hexdigest()
    expected={r['id'] for r in map(json.loads,(ROOT/'artifacts/runs/train_r4x10_t16_cachedprof/specs.jsonl').read_text().splitlines())}
    run_integrity={}
    for folder in sorted((OUT/'runs').iterdir()):
        execution=folder/'exec.jsonl'
        if not execution.exists() or not (folder/'stats.json').exists():continue
        assert hashlib.sha256((folder/'specs.jsonl').read_bytes()).hexdigest()==specs_hash
        with execution.open() as stream: actual=[json.loads(line)['id'] for line in stream if line.strip()]
        assert len(actual)==len(set(actual))==len(expected) and set(actual)==expected
        run_integrity[folder.name]=dict(samples=len(actual),complete_unique_ids=True,specs_byte_identical=True)
    verification=dict(runs=run_integrity,active_files=len(before),active_sha256_unchanged=True,tests=int(count),
                      cloud_launched=False,large_local_rebuilds=[],specs='Reused byte-identical train_r4x10 specs; n=10; train LOSO calibration')
    (OUT/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    lines=['# TASK 16c results','',
      'Completed the local work on existing LLM profiles. An evidence-aware cloud Stage F run is now required; requests are prepared and no cloud job was launched.', '',
      '## Train-only diagnosis','',
      f"Archived pre-T16 OOF PA: **{diagnosis['before']['pa']:.6f}**. Archived LLM-profile OOF PA: **{diagnosis['after']['pa']:.6f}**. There are {len(diagnosis['affected'])} train shops with a measured drop.", '',
      'Diagnosis uses the original 0762aff canonical classification semantics, with the answer-neutral empty-series validation guard. The running diagnosis pinned that original code before the classification fix; the harness explicitly reloads the base code for reproducible future runs. Gated rebuilds use the final fixes. Each nonempty section was removed independently, followed by a canonical rebuild and execution of the original cached specs for that shop. After the first 45-minute checkpoint exposed slow repeated queries, execution memoizes equivalent parsed queries within one question/build. The key retains all semantic parameters, repairs and NLU changes, omitting only unused reason text and capability_measure for ordinary measures. Every original sample ID, spec metadata and vote is restored. Timeouts remain abstentions for equivalent samples. A synthetic regression proves full-record equality against ordinary execution; per-build unique-call receipts are under execution_receipts/. Valid completed non-memoized ablations were preserved on resume. A later setup audit found that the isolated profile parent lacked the inventory link needed for README stock-cutoff restoration; affected caches were invalidated and the run restarted with that context restored. Invalidated outputs are archived under invalidated_without_inventory/ and are excluded from all reported scores. Tables below show the change in per-shop LOSO OOF PA after removing a section; positive values indicate recovery. Each section configuration recalibrates the pooled train votes, so threshold interactions are included. A dash marks a rebuild that could not be completed or a cloud-only shop. The ∅ symbol means the section was absent, so no local intervention was run.', '',
      '| Shop | Pre-T16 | LLM | '+ ' | '.join(ablations)+' |',
      '|---|---:|---:|'+ '|'.join('---:' for _ in ablations)+'|']
    for shop in sorted(diagnosis['affected']):
        cells=[]
        profile=json.loads((ROOT/f'artifacts/profiles_t16_llm/{shop}.json').read_text())
        for section,item in ablations.items():
            if not profile['conventions'].get(section):cells.append('∅')
            elif shop not in item['replayed_shops']:cells.append('—')
            else:cells.append(f"{item['stats']['shops'][shop]-diagnosis['after']['shops'][shop]:+.6f}")
        lines.append(f"| {shop} | {diagnosis['before']['shops'][shop]:.6f} | {diagnosis['after']['shops'][shop]:.6f} | "+' | '.join(cells)+' |')
    lines += ['', 'Pooled OOF PA after removing each section: ' + '; '.join(f"{section} {item['stats']['pa']:.6f}" for section,item in ablations.items()) + '.']
    lines+=['','Full results and replayed-shop lists: `artifacts/task16c/ablation_results.json`. Build failures are retained as `*_traceback.txt`; an unsuccessful rebuild never substitutes an old canon and claims success.', '',
      '## Generic fixes','',
      'Across all 44 profiles, non-F mappings/rules/units/date ranges and non-F confidence fields match the restored profiles. Evidence: profile_base_comparison.json and profile_confidence_comparison.json.', '',
      'biz_127 did not fail in raw parsing: validation summed an empty string-typed order-ID series to an empty string and called `int(\'\')`. Boolean casting before counting fixes the crash. Original traceback:', '', '```text',
      (OUT/'biz_127_traceback.txt').read_text().rstrip(),'```','',
      'dev_013’s “166 duplicates” are exact duplicates already removed by the existing deduplicator. They were not the blocking failure. The blocking quantity check counted voucher rows as goods: one row-kind rule caused all unmatched rows to acquire an explicit goods override, suppressing existing non-goods detection. Only actually matched rules now override that detection. Its self-adjustment link also subtracted invoice totals from each sale; independent arithmetic verification rejects it. No shop-specific runtime rule was added. Both rebuilt shops pass validation. biz_127 retains 128,293 lines after removing 2,899 exact duplicate exports; dev_013 retains 31,987 lines after removing 166. Both have zero duplicate (order_id, line_no) keys. See bug_verification.json and the isolated gated build reports.', '',
      '## Evidence and data gates','',
      'Every wire entry requires an evidence string. Production collection verifies Unicode/whitespace-normalized verbatim occurrence in the README and whole-header or full-description mentions for every referenced input column. Legacy runtime profiles retain optional evidence so archived profiles can be diagnosed; production collection rejects missing evidence. Samples and the final voted declarations are both gated. References must also survive deterministic profile repair and exist in the mapped frames, preventing stale extra-field references from reaching canonical joins.', '',
      'The new README-only evidence audit rejects all 276 existing declarations; none supplies qualifying evidence (strict_evidence_audit.json). Existing profiles were separately tested with data gates alone, as required before new cloud responses. Gates and rebuilds share the same pre-convention mapped frames: raw frames are released first, and the build consumes the mapped frames while restoring their exact parsing diagnostics and extension descriptions. A profile-identity guard rejects stale reuse, and a synthetic regression proves complete table/diagnostic equality against ordinary rebuilding. This does not manufacture README evidence for the old responses. Thresholds: non-goods rules match at most 5% of rows, at least 98% of matches look non-goods, and no populated qty/product/amount row is removed, unless explicit README non-goods language warrants an override. Order/ticket keys must be the mapped order identifier; values must be observed and constant in at least 98% of groups, including repeated groups. Default line/ledger declarations are rejected because they can disable deterministic arithmetic repair. Composite/multi-value coverage must reach 80%; composites must contain variable fields and at least three distinct matched values. URL/image fields have no supported measure and are rejected. Revenue declarations must be numeric and cannot name identifiers. Adjustment links require an independent gross/net amount and 98% numeric consistency (one currency unit tolerance). Unverifiable declarations fail closed.', '',
      '| Section | Accepted entries | Rejected entries |','|---|---:|---:|']
    for section in ablations:lines.append(f'| {section} | {totals[(section,True)]} | {totals[(section,False)]} |')
    lines+=['','Accepted/rejected entry identities and reasons are stored in `gate_decisions/*.json` and isolated profile reports. The runtime collector saves the same decisions in profiles and `.conventions.md` reports. At most one shop is resident. `biz_124` and `dev_006` require cloud data verification and rebuild; they were not loaded locally.', '',
      '## Section selection','',
      'The first data-only gate run scored 0.653667 because a tautologically constant order identifier was marked as revenue. The generic numeric/identifier safeguard rejects that declaration; the affected shop was rebuilt and all configuration calibration was refreshed. Earlier metrics are preserved in gate_results_before_revenue_check.json.', '',
      f"Gated-all OOF PA: **{gate['stats']['pa']:.6f}**. Sections are tested alone, ordered by measured benefit, then added only when pooled train LOSO OOF does not drop. Configurations reuse already-executed shop results only for exactly identical local convention entries; voting and calibration run afresh for every configuration. Final sections: **{', '.join(selection['final_sections']) or 'none'}**; OOF PA: **{selection['final_pa']:.6f}**. Active restored artifacts remain unchanged.", '',
      '| Configuration | OOF PA | Kept |','|---|---:|---|']
    for s,stats in selection['single_sections'].items():lines.append(f"| only {s} | {stats['pa']:.6f} | ordering trial |")
    for row in selection['configurations']:lines.append(f"| {', '.join(row['sections']) or 'none'} | {row['pa']:.6f} | {row.get('kept',True)} |")
    lines+=['', 'No train entries survived for multi-value or adjustment links; those sections remain disabled.', '',
      'Cloud-excluded train shops retain their pre-T16 archived executions in gated/selection configurations. Unaffected shops whose declarations were empty also retain their identical legacy executions. The report makes no claim to a gated cloud rebuild. Threshold fitting excludes each scored shop; choosing a configuration on pooled OOF retains selection optimism. Policy: `artifacts/task16c/section_policy.json`; concrete isolated profiles: `artifacts/task16c/profiles_selected/`. Per-configuration runs, calibration folds and OOF predictions are under `artifacts/task16c/runs/`.', '',
      '## Cloud handoff','',
      'Prepared batch: `artifacts/task16c/cloud/profiler/F/requests.jsonl` and `batch/` (88 requests, 176 choices, 44 shops). It reuses existing bounded contexts without opening another raw shop. Profiles and inventory paths are isolated beneath `artifacts/task16c/cloud`. Claude should launch the existing cloud server; no local model is needed. Commands below were prepared, not executed:', '',
      '```bash',
      '.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --launch --remote-dir /marimo/work/shop_profiler_task16c',
      '# After the job: collect locally for small shops; large declarations defer to cloud.',
      '.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --collect --pull',
      '# On cloud, collect with full large-shop data verification:',
      '.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --collect --cloud-data-verification',
      '```','',
      'Do not overwrite active artifacts. Rebuild changed shops in isolated canon directories, including biz_124/dev_006 on cloud, then repeat train-only section selection with the new evidence-bearing responses. `--convention-sections none` (or the selected comma-separated sections) applies a train-selected policy during collection. No public evaluation is part of this handoff.', '',
      '## Verification and delivery','',
      f'Required suite: `.venv/bin/python -m unittest discover -s tests` — **{count} passed** under the public-gold audit guard. No submission gold was opened, no public evaluation was run, and no model was downloaded or executed locally. Active profile/canon hashes match across {len(before)} files. `git diff --check` passed.', '',
      'The supplied HEAD was 0762aff; the actual checkout was its docs-only successor 422341d. Both commits are preserved. The bundle is based on 0762aff and includes that task-spec successor plus this implementation. Workspace `.git` was never modified. Delivery: `artifacts/task16c/task16c.bundle`; commit and verification are recorded in `artifacts/task16c/commit.txt`. Large ignored experimental artifacts remain in this workspace. The selected old-profile artifacts are data-only experiments; production collection still requires the missing README evidence, so new cloud responses are required.', '',
      'Phase estimates announced up front: diagnosis/setup 15–25 min, gates/fixes 30–50 min, sequential ablation and selection 45–90 min, verification/packaging 10–15 min. At the first 45-minute ablation check, only five interventions had completed; the job was stopped and resumed with tested deterministic memoization. The revised remaining estimate was 60–100 minutes with a 30-minute checkpoint. The inventory-link correction required another restart and reset that checkpoint. The first gated check found a stale alias reference after deterministic mapping repair; collection was strengthened to reject such entries and cached executions are reused only when the accepted declarations are unchanged. The resumed elapsed time is retained in diagnose_elapsed.json; gate_elapsed.json records the latest targeted refresh, while the complete successful gate pass took 1916.36 seconds. Earlier attempts and waiting are excluded from these invocation timings; long jobs were inspected only at announced checkpoints.', '']
    (ROOT/'docs/TASK_16c_results.md').write_text('\n'.join(lines))

if __name__=='__main__':main()
