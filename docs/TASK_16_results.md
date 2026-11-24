# TASK 16 results

Local implementation and cached-profile replay are complete. Cloud convention profiling is the next required step; it was prepared and was not launched. No local model was downloaded or run. The TASK 16 audit/replays use train labels and label-free public inputs. A pre-existing unit-test violation of the public-reference boundary was discovered and corrected; see the incident section below.

## Implementation

- Added validated, cached profiler stage F for column grains, row kinds and invoice inheritance, abbreviation/nickname joins, multi-value cells, composite fields and adjustment links. Missing/null convention sections preserve deterministic legacy behavior. The profiler receives README, headers, sample values, mappings and stable extra-column names; invalid references/regexes and stale mappings are rejected.
- Canon applies row-kind rules before header reduction, inherits missing values from goods anywhere in the invoice, drops declared furniture, resolves aliases with categories while retaining ambiguity, extracts composite parts, and applies gross adjustments once. Already-net targets are preserved. Repeated order/ticket amounts retain grouping keys through persistence; declared amounts are protected from legacy arithmetic repair.
- Engine aggregates repeated measures once per declared key, rejects conflicting repeated amounts and unallocated product attribution, excludes non-goods from quantity/cost/product measures, and retains fees/adjustments in invoice revenue. service_count and existing other_tables count explode declared jobs; ticket money stays intact. Explicit equal allocation is supported by the cell helper; unspecified allocation raises instead of guessing.
- Applied conventions are recorded in canonical diagnostics, answer evidence and query quality. Added convention_dependency calibration candidate; existing candidates win ties. QuerySpec needs no new construct: existing measure, params.field, filters and grouping suffice. Specs were reused byte-for-byte. No spec generation was performed.

## Convention audit

All 44 READMEs are conservatively extracted in [the evidence inventory](TASK_16_convention_audit.md), backed by artifacts/task16/convention_audit.json. Column descriptions are retained as a superset of convention sentences. The train proxy wrong/abstain audit is artifacts/task16/proxy_audit.json, with question, prediction, generated measures, executor errors and README line evidence. Counts are multi-label static triage: touching a partially/ignored convention is a hypothesis, not proof that the convention caused the error. Many train proxy grains and returns are already partly implemented; no shop-specific profile patch was applied.

The labeled proxy READMEs do not provide alias/job/composite/trade-in interventions equivalent to the unusual public ledgers. Synthetic tests exercise those semantics, but their real-shop effect remains unmeasured until cloud profiles are collected.

## Train LOSO OOF PA

Overall: **0.667333 → 0.667333**, delta +0.000000. Correct/wrong/abstain after: 2273/271/456 of 3000.

| Proxy | Before PA | After PA | Delta |
|---|---:|---:|---:|
| biz_102 | 0.865546 | 0.865546 | +0.000000 |
| biz_104 | 0.747899 | 0.747899 | +0.000000 |
| biz_106 | 0.344538 | 0.344538 | +0.000000 |
| biz_108 | 0.873950 | 0.873950 | +0.000000 |
| biz_109 | 0.593220 | 0.593220 | +0.000000 |
| biz_112 | 0.559322 | 0.559322 | +0.000000 |
| biz_115 | 0.872881 | 0.872881 | +0.000000 |
| biz_116 | 0.805085 | 0.805085 | +0.000000 |
| biz_118 | 0.525424 | 0.525424 | +0.000000 |
| biz_119 | 0.703390 | 0.703390 | +0.000000 |
| biz_120 | 0.652542 | 0.652542 | +0.000000 |
| biz_123 | 0.415254 | 0.415254 | +0.000000 |
| biz_128 | 0.720339 | 0.720339 | +0.000000 |
| biz_130 | 0.669492 | 0.669492 | +0.000000 |

Selected calibration: **type_provenance_entity**. Candidate OOF PA: `{"convention_dependency": 0.6663333333333333, "type": 0.6663333333333333, "type_dependency": 0.665, "type_provenance": 0.6663333333333333, "type_provenance_entity": 0.6673333333333333, "type_quality": 0.646}`. convention_dependency is selected only if it strictly improves over existing candidates. Threshold folds exclude each target shop; model selection on pooled OOF retains selection optimism.

## Per-convention wrong/abstain counts

These are multi-label question-touch counts, including newly wrong/abstained questions. They measure remaining exposure, not confirmed causal failures. Full per-shop counts: artifacts/task16/proxy_convention_counts.json.

| Convention | Before | After |
|---|---:|---:|
| adjustment_links | 0 | 0 |
| alias_tables | 0 | 0 |
| composite_columns | 0 | 0 |
| grain | 100 | 100 |
| ledger_semantics | 76 | 76 |
| multi_value_columns | 0 | 0 |
| row_kinds | 34 | 34 |

## Public label-free statistics

| Shop | Answered | Abstain | Answers changed vs r4x10 |
|---|---:|---:|---:|
| dev_001 | 65 | 22 | 0 |
| dev_002 | 36 | 5 | 0 |
| dev_003 | 98 | 31 | 0 |
| dev_004 | 67 | 29 | 0 |
| dev_005 | 66 | 21 | 0 |
| dev_006 | 82 | 29 | 0 |
| dev_007 | 49 | 11 | 0 |
| dev_008 | 60 | 39 | 0 |
| dev_009 | 21 | 0 | 0 |
| dev_010 | 56 | 3 | 0 |
| dev_011 | 26 | 14 | 0 |
| dev_012 | 22 | 28 | 0 |
| dev_013 | 38 | 19 | 0 |
| dev_014 | 35 | 28 | 0 |

## Replay and bounds

Replay destinations are artifacts/runs/train_r4x10_t16 and public_r4x10_t16. scripts/task16_replay.py invokes pipeline.run exec/vote with --n 10 --workers 1 and train --leave-shop-out, then fits train LOSO calibration before public vote. This is an incremental replay: all legacy profiles have empty convention sections, so convention operations are identity operations. Samples depending on cogs/gross_profit/net_profit are re-executed for the goods-only cost correction; compatible remaining executions are carried forward with convention features refreshed. This does not claim a full fresh execution of every sample.
Train: 172 re-executed / 29828 reused. Public: 150 re-executed / 9850 reused. Integrity assertions cover complete unique IDs, byte-identical specs, unchanged carried-forward answers and absence of hand-authored convention profiles. See artifacts/task16/verification.json and replay_plan.json.
Final code refinements were checked against cached-profile inputs in artifacts/task16/compatibility.json: no canonical snapshot has convention metadata/row_kind, no stored spec names service_count, and no cost-dependent sample supplies unit parameters. This establishes that those refinements cannot change replayed answer values. Launch-time source hashes and final delivered source hashes are recorded separately in source_hashes.json and final_source_hashes.json. The replay was not repeated merely to refresh evidence-only code.
No small-shop canonical snapshot needs rebuilding before new profiles: absent convention sections are a no-op and no small table was skipped for the corrected datetime-assignment failure. Canonical tables are unchanged. Shops over 300k raw rows remain cloud rebuilds: **biz_124 (305,973)**, **dev_006 (302,800)**. Rebuild only profiles changed by stage F, one shop at a time; rebuild the two large shops in cloud.

## Unit-test data-boundary incident

The initial required full-suite runs executed the existing test_foundation evaluator-wiring test, which opened the real submission_gold.jsonl and invoked public evaluation on a deliberately invalid synthetic prediction. This violated the requested boundary. It was discovered during source review, not from inspecting reference values. No reference values or test evaluation results were used to implement conventions, classify proxy errors, calibrate train, or compute public replay statistics. The generated artifacts/eval/wrong_errors.jsonl and wrong_scores.jsonl were removed without inspecting their contents.
Replaced that test with a self-contained synthetic train fixture. The pre-existing PoT test also used a synthetic file with the prohibited filename; its evaluation now uses a separate synthetic train fixture. Added tests/test_00_data_boundary.py, which installs a process-wide audit hook before full-suite discovery and rejects every open of the prohibited filename. The final full-suite verification runs under this guard. The original no-read/no-public-eval constraint was therefore not fully met during the initial unit-test runs; this report does not claim otherwise.

## Cloud handoff — ready for Claude

Prepared requests: artifacts/profiler/F/requests.jsonl; upload batch: artifacts/profiler/F/batch/. Claude should launch against the existing cloud vLLM Qwen3-14B server (served model qwen3-14b); no local server or model is needed. Commands below are prepared, not executed:

```bash
# From this checkout, upload prompts and launch the existing cloud runner:
.venv/bin/python -m canon.run stage F --launch --remote-dir /marimo/work/shop_profiler_task16
# After the GPU job finishes, collect and validate cached profiles:
.venv/bin/python -m canon.run stage F --collect --pull
# On cloud, rebuild changed profiles, including the >300k-row shops:
# python -m canon.run stage build --shops <comma-separated changed shop IDs>
```

The launcher uses llm.remote_runner with model qwen3-14b and the existing vLLM endpoint. Preserve the current profiles/canonical snapshots before collection for changed-profile comparison. After collection, perform a fresh execution replay in new run directories with the same specs, --n 10 --workers 1 and train --leave-shop-out, recalibrate train, then vote public using that calibration. The guarded incremental replay intentionally refuses nonempty stage-F profiles.

## Verification, timing and delivery

Full suite command: `.venv/bin/python -m unittest discover -s tests`. **243 tests passed** under the public-gold audit guard. Log: artifacts/task16/tests.log. Tests include only synthetic hand-checked convention profiles; none were installed as runtime overrides. `git diff --check` passed.
Estimates were announced before work: inspection 5–10 min; implementation initially 20–40 min, refined after reading to implementation/audit 45–75 min; sequential rebuild/replay initially 60–80 min, narrowed to incremental replay 10–20 min. At the 20-minute check, public execution was still running; the remaining estimate was revised once by 10 minutes and inspected at that deadline. Final verification/packaging was estimated at 10–15 min, with report/bundle work narrowed to 2–3 min. No periodic replay polling was used. Measured replay elapsed: 1259.07 s.
Delivery: artifacts/task16/task16.bundle (created in a temporary writable Git repository; workspace .git remains untouched). Code, tests, scripts and report documents are bundled; ignored execution/audit artifacts remain in this workspace. Bundle verification and commit are recorded in artifacts/task16/commit.txt.
