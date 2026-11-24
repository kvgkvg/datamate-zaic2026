# TASK 16c results

Completed the local work on existing LLM profiles. An evidence-aware cloud Stage F run is now required; requests are prepared and no cloud job was launched.

## Train-only diagnosis

Archived pre-T16 OOF PA: **0.667333**. Archived LLM-profile OOF PA: **0.258667**. There are 17 train shops with a measured drop.

Diagnosis uses the original 0762aff canonical classification semantics, with the answer-neutral empty-series validation guard. The running diagnosis pinned that original code before the classification fix; the harness explicitly reloads the base code for reproducible future runs. Gated rebuilds use the final fixes. Each nonempty section was removed independently, followed by a canonical rebuild and execution of the original cached specs for that shop. After the first 45-minute checkpoint exposed slow repeated queries, execution memoizes equivalent parsed queries within one question/build. The key retains all semantic parameters, repairs and NLU changes, omitting only unused reason text and capability_measure for ordinary measures. Every original sample ID, spec metadata and vote is restored. Timeouts remain abstentions for equivalent samples. A synthetic regression proves full-record equality against ordinary execution; per-build unique-call receipts are under execution_receipts/. Valid completed non-memoized ablations were preserved on resume. A later setup audit found that the isolated profile parent lacked the inventory link needed for README stock-cutoff restoration; affected caches were invalidated and the run restarted with that context restored. Invalidated outputs are archived under invalidated_without_inventory/ and are excluded from all reported scores. Tables below show the change in per-shop LOSO OOF PA after removing a section; positive values indicate recovery. Each section configuration recalibrates the pooled train votes, so threshold interactions are included. A dash marks a rebuild that could not be completed or a cloud-only shop. The ∅ symbol means the section was absent, so no local intervention was run.

| Shop | Pre-T16 | LLM | grain | row_kinds | alias_tables | multi_value_columns | composite_columns | adjustment_links |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| biz_103 | 0.613445 | 0.605042 | +0.008403 | +0.000000 | +0.000000 | +0.000000 | ∅ | ∅ |
| biz_106 | 0.344538 | 0.084034 | +0.260504 | +0.000000 | ∅ | +0.000000 | ∅ | +0.000000 |
| biz_107 | 1.000000 | 0.275000 | +0.725000 | +0.000000 | ∅ | ∅ | ∅ | ∅ |
| biz_108 | 0.873950 | 0.252101 | +0.621849 | +0.000000 | ∅ | +0.000000 | +0.000000 | +0.000000 |
| biz_109 | 0.593220 | 0.194915 | +0.364407 | +0.000000 | ∅ | +0.000000 | +0.000000 | +0.033898 |
| biz_111 | 0.686441 | -0.440678 | -0.016949 | +0.661017 | ∅ | +0.000000 | +0.042373 | +0.000000 |
| biz_112 | 0.559322 | 0.177966 | +0.381356 | +0.000000 | -0.033898 | +0.000000 | ∅ | ∅ |
| biz_113 | 0.975000 | -0.825000 | +0.000000 | +1.800000 | ∅ | ∅ | ∅ | ∅ |
| biz_114 | 0.975000 | -0.475000 | +0.000000 | +1.450000 | ∅ | ∅ | ∅ | ∅ |
| biz_115 | 0.872881 | 0.194915 | +0.000000 | +0.000000 | ∅ | +0.000000 | +0.000000 | +0.677966 |
| biz_121 | 0.542373 | 0.228814 | -0.186441 | +0.000000 | -0.008475 | +0.000000 | -0.059322 | +0.000000 |
| biz_122 | 0.677966 | -0.516949 | +0.008475 | +1.194915 | +0.169492 | +0.000000 | ∅ | +0.000000 |
| biz_124 | 0.440678 | 0.042373 | — | — | ∅ | — | ∅ | — |
| biz_125 | 0.975000 | 0.325000 | +0.625000 | +0.000000 | ∅ | ∅ | ∅ | ∅ |
| biz_127 | 0.720339 | -0.508475 | +0.000000 | +0.694915 | ∅ | +0.000000 | +0.466102 | +0.000000 |
| biz_128 | 0.720339 | -0.245763 | +1.016949 | +0.000000 | +0.025424 | ∅ | ∅ | ∅ |
| biz_129 | 0.847458 | -0.389831 | +0.000000 | +0.677966 | ∅ | +0.000000 | ∅ | ∅ |

Pooled OOF PA after removing each section: grain 0.375333; row_kinds 0.429000; alias_tables 0.271333; multi_value_columns 0.258667; composite_columns 0.275333; adjustment_links 0.286667.

Full results and replayed-shop lists: `artifacts/task16c/ablation_results.json`. Build failures are retained as `*_traceback.txt`; an unsuccessful rebuild never substitutes an old canon and claims success.

## Generic fixes

Across all 44 profiles, non-F mappings/rules/units/date ranges and non-F confidence fields match the restored profiles. Evidence: profile_base_comparison.json and profile_confidence_comparison.json.

biz_127 did not fail in raw parsing: validation summed an empty string-typed order-ID series to an empty string and called `int('')`. Boolean casting before counting fixes the crash. Original traceback:

```text
Traceback (most recent call last):
  File "<stdin>", line 12, in <module>
  File "/home/kvgkvg/Documents/ZAIC/datamate/canon/validate.py", line 36, in validate
    add('order_id_present', ids.sum(), len(orders), table='orders')
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/kvgkvg/Documents/ZAIC/datamate/canon/validate.py", line 17, in add
    checks.append(dict(name=name, table=table, matched=int(matched), total=int(total), ratio=ratio,
                                                       ~~~^^^^^^^^^
ValueError: invalid literal for int() with base 10: ''
```

dev_013’s “166 duplicates” are exact duplicates already removed by the existing deduplicator. They were not the blocking failure. The blocking quantity check counted voucher rows as goods: one row-kind rule caused all unmatched rows to acquire an explicit goods override, suppressing existing non-goods detection. Only actually matched rules now override that detection. Its self-adjustment link also subtracted invoice totals from each sale; independent arithmetic verification rejects it. No shop-specific runtime rule was added. Both rebuilt shops pass validation. biz_127 retains 128,293 lines after removing 2,899 exact duplicate exports; dev_013 retains 31,987 lines after removing 166. Both have zero duplicate (order_id, line_no) keys. See bug_verification.json and the isolated gated build reports.

## Evidence and data gates

Every wire entry requires an evidence string. Production collection verifies Unicode/whitespace-normalized verbatim occurrence in the README and whole-header or full-description mentions for every referenced input column. Legacy runtime profiles retain optional evidence so archived profiles can be diagnosed; production collection rejects missing evidence. Samples and the final voted declarations are both gated. References must also survive deterministic profile repair and exist in the mapped frames, preventing stale extra-field references from reaching canonical joins.

The new README-only evidence audit rejects all 276 existing declarations; none supplies qualifying evidence (strict_evidence_audit.json). Existing profiles were separately tested with data gates alone, as required before new cloud responses. Gates and rebuilds share the same pre-convention mapped frames: raw frames are released first, and the build consumes the mapped frames while restoring their exact parsing diagnostics and extension descriptions. A profile-identity guard rejects stale reuse, and a synthetic regression proves complete table/diagnostic equality against ordinary rebuilding. This does not manufacture README evidence for the old responses. Thresholds: non-goods rules match at most 5% of rows, at least 98% of matches look non-goods, and no populated qty/product/amount row is removed, unless explicit README non-goods language warrants an override. Order/ticket keys must be the mapped order identifier; values must be observed and constant in at least 98% of groups, including repeated groups. Default line/ledger declarations are rejected because they can disable deterministic arithmetic repair. Composite/multi-value coverage must reach 80%; composites must contain variable fields and at least three distinct matched values. URL/image fields have no supported measure and are rejected. Revenue declarations must be numeric and cannot name identifiers. Adjustment links require an independent gross/net amount and 98% numeric consistency (one currency unit tolerance). Unverifiable declarations fail closed.

| Section | Accepted entries | Rejected entries |
|---|---:|---:|
| grain | 17 | 94 |
| row_kinds | 32 | 44 |
| alias_tables | 15 | 1 |
| multi_value_columns | 1 | 23 |
| composite_columns | 4 | 11 |
| adjustment_links | 0 | 24 |

Accepted/rejected entry identities and reasons are stored in `gate_decisions/*.json` and isolated profile reports. The runtime collector saves the same decisions in profiles and `.conventions.md` reports. At most one shop is resident. `biz_124` and `dev_006` require cloud data verification and rebuild; they were not loaded locally.

## Section selection

The first data-only gate run scored 0.653667 because a tautologically constant order identifier was marked as revenue. The generic numeric/identifier safeguard rejects that declaration; the affected shop was rebuilt and all configuration calibration was refreshed. Earlier metrics are preserved in gate_results_before_revenue_check.json.

Gated-all OOF PA: **0.667333**. Sections are tested alone, ordered by measured benefit, then added only when pooled train LOSO OOF does not drop. Configurations reuse already-executed shop results only for exactly identical local convention entries; voting and calibration run afresh for every configuration. Final sections: **alias_tables, composite_columns, grain, row_kinds**; OOF PA: **0.667333**. Active restored artifacts remain unchanged.

| Configuration | OOF PA | Kept |
|---|---:|---|
| only grain | 0.667333 | ordering trial |
| only row_kinds | 0.667333 | ordering trial |
| only alias_tables | 0.667333 | ordering trial |
| only composite_columns | 0.667333 | ordering trial |
| none | 0.667333 | True |
| alias_tables | 0.667333 | True |
| alias_tables, composite_columns | 0.667333 | True |
| alias_tables, composite_columns, grain | 0.667333 | True |
| alias_tables, composite_columns, grain, row_kinds | 0.667333 | True |

No train entries survived for multi-value or adjustment links; those sections remain disabled.

Cloud-excluded train shops retain their pre-T16 archived executions in gated/selection configurations. Unaffected shops whose declarations were empty also retain their identical legacy executions. The report makes no claim to a gated cloud rebuild. Threshold fitting excludes each scored shop; choosing a configuration on pooled OOF retains selection optimism. Policy: `artifacts/task16c/section_policy.json`; concrete isolated profiles: `artifacts/task16c/profiles_selected/`. Per-configuration runs, calibration folds and OOF predictions are under `artifacts/task16c/runs/`.

## Cloud handoff

Prepared batch: `artifacts/task16c/cloud/profiler/F/requests.jsonl` and `batch/` (88 requests, 176 choices, 44 shops). It reuses existing bounded contexts without opening another raw shop. Profiles and inventory paths are isolated beneath `artifacts/task16c/cloud`. Claude should launch the existing cloud server; no local model is needed. Commands below were prepared, not executed:

```bash
.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --launch --remote-dir /marimo/work/shop_profiler_task16c
# After the job: collect locally for small shops; large declarations defer to cloud.
.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --collect --pull
# On cloud, collect with full large-shop data verification:
.venv/bin/python -m canon.run stage F --artifacts artifacts/task16c/cloud --collect --cloud-data-verification
```

Do not overwrite active artifacts. Rebuild changed shops in isolated canon directories, including biz_124/dev_006 on cloud, then repeat train-only section selection with the new evidence-bearing responses. `--convention-sections none` (or the selected comma-separated sections) applies a train-selected policy during collection. No public evaluation is part of this handoff.

## Verification and delivery

Required suite: `.venv/bin/python -m unittest discover -s tests` — **269 passed** under the public-gold audit guard. No submission gold was opened, no public evaluation was run, and no model was downloaded or executed locally. Active profile/canon hashes match across 355 files. `git diff --check` passed.

The supplied HEAD was 0762aff; the actual checkout was its docs-only successor 422341d. Both commits are preserved. The bundle is based on 0762aff and includes that task-spec successor plus this implementation. Workspace `.git` was never modified. Delivery: `artifacts/task16c/task16c.bundle`; commit and verification are recorded in `artifacts/task16c/commit.txt`. Large ignored experimental artifacts remain in this workspace. The selected old-profile artifacts are data-only experiments; production collection still requires the missing README evidence, so new cloud responses are required.

Phase estimates announced up front: diagnosis/setup 15–25 min, gates/fixes 30–50 min, sequential ablation and selection 45–90 min, verification/packaging 10–15 min. At the first 45-minute ablation check, only five interventions had completed; the job was stopped and resumed with tested deterministic memoization. The revised remaining estimate was 60–100 minutes with a 30-minute checkpoint. The inventory-link correction required another restart and reset that checkpoint. The first gated check found a stale alias reference after deterministic mapping repair; collection was strengthened to reject such entries and cached executions are reused only when the accepted declarations are unchanged. The resumed elapsed time is retained in diagnose_elapsed.json; gate_elapsed.json records the latest targeted refresh, while the complete successful gate pass took 1916.36 seconds. Earlier attempts and waiting are excluded from these invocation timings; long jobs were inspected only at announced checkpoints.
