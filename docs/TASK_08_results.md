# TASK 08 — answer policy and offline replay

Implemented against baseline `0c3d121`. Stored Qwen3-14B specs were replayed locally, one shop at a time. No generation, network access, model download, or business-specific production rule was used. Gold enters only the evaluator and the evidence report.

## Changes

- Engine failures default to abstain. Unanswerable requires `period_outside_data` or a source-profile-backed `info_not_recorded`; unverified model votes cannot bypass the policy through calibration. Exec rows retain reason codes, including validation, entity ambiguity, exceptions and timeouts.
- Restore line amounts from quantity × price minus line discount, or a single order's merchandise subtotal. Restore base quantity from recorded conversions and log derivation counts in evidence.
- Restore sale dates from timestamps and line extensions. Exclude undated synthetic spreadsheet subtotal rows only with aggregate labels and no item quantity/price; genuinely undated transactions remain failures.
- Normalize dimension aliases, remove period/shop context dimensions, coerce boolean strings, normalize singleton equality lists, and reject malformed membership lists. Resolve name filters to the same entity keys used by explicit mentions.
- Delivery batches count distinct order/batch keys. Stock filters normalize name/code keys, and undated snapshots receive a cutoff only when the inventory README explicitly states end-of-last-data-day semantics. No historical snapshot is invented. Ingredient filters resolve the full recorded ingredient string without splitting combinations.
- Prompt/catalog and deterministic question repairs cover extrema, top N, average order value, and revenue share. Temporal group dimensions include day, month, week, and hour. JSON parsing tolerates fences and missing closing braces while rejecting incomplete values. Non-thinking generation has a 1,024-token minimum (the existing default remains 3,072).

## Reproduction

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/exp_think_off --output-dir artifacts/task08/after_500
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/train_round0b --output-dir artifacts/task08/after_round0b
```

Baseline replays used the original code, preserved separately under `/tmp/datamate-task08-baseline` before implementation. Both runs use the same canonical artifacts, source profiles and per-question 20-second execution deadline; shops load sequentially. Each stored spec is one sample; this is executor replay, not a newly generated or calibrated submission.

Input SHA-256:

- `exp_think_off/specs.jsonl`: `46955fd579a34f7cb1b58614a7a4907514d151800f0e96534793460e837015d0`
- `train_round0b/specs.jsonl`: `899a84b22046538d0f0d9d28b1cfe527eb3af67c7c9c8484984f955b5020df34`

## Evaluation evidence

The subset delivery example (`biz_118`, February 2025) now returns **737**, matching the reference; it previously failed on a period entity. The September 2025 ingredient example (`biz_120`, Ibuprofen) now returns **10,351,400**, matching the reference; it previously failed on a list-valued equality filter. Five stock queries now match references: 102, 76, 23, 94 and 108 units. Their snapshot cutoff is recovered from each inventory README's explicit last-data-day statement and the source profile's data end, never from the evaluation reference or the question's current day.

Malformed model constraints remain visible: the other subset delivery query invents a vehicle entity, two ingredient queries invent product filters, another requests a spurious period difference, and another adds a prescription-only constraint. These are left as abstentions or measured wrong answers rather than silently dropping meaningful filters. The sixth `stock_at_end` question asks for an out-of-stock item count but its stored spec requests total quantity; fixed-spec replay does not replace arbitrary incorrect measures.

The same grouped gross-profit query reaches the 20-second deadline in both subset replays. It remains an abstention. No unrelated performance refactor was introduced.

## Before/after metrics

PA = (correct − wrong) / sample count.

| Replay | Before C/W/A | After C/W/A | Before PA | After PA |
|---|---:|---:|---:|---:|
| 500-question subset | 119/243/138 | 192/77/231 | -0.248000 | 0.230000 |
| train_round0b (3,000) | 824/724/1452 | 895/444/1661 | 0.033333 | 0.150333 |

## Reason-code histogram

Counts cover all abstain/unanswerable execution rows. Baseline rows have no typed codes; they are retained as `legacy_untyped`, not retroactively reclassified.

| Type / code | Before 500 | After 500 | Before round0b | After round0b |
|---|---:|---:|---:|---:|
| abstain / ambiguous_entity | 0 | 91 | 0 | 141 |
| abstain / engine_exception | 0 | 1 | 0 | 1 |
| abstain / engine_gap | 0 | 54 | 0 | 176 |
| abstain / invalid_spec | 0 | 58 | 0 | 825 |
| abstain / legacy_untyped | 138 | 0 | 1452 | 0 |
| abstain / timeout | 0 | 1 | 0 | 0 |
| abstain / unsupported_dimension | 0 | 24 | 0 | 51 |
| abstain / unverified_unanswerable | 0 | 2 | 0 | 467 |
| unanswerable / info_not_recorded | 0 | 0 | 0 | 1 |
| unanswerable / legacy_untyped | 173 | 0 | 289 | 0 |
| unanswerable / period_outside_data | 0 | 4 | 0 | 6 |

## Validation and limits

- All **154 tests pass** (`artifacts/task08/tests.log`); `git diff --check` passes. New tests cover verified absence versus missing canonical fields, engine-failure policy, vote enforcement, timestamp/line dates, subtotal guards, derivations, booleans/list filters, delivery deduplication, stock aliases/cutoffs, full ingredient strings, phrase outputs, and safe JSON recovery.
- Subset timeouts: before **1**, after **1**; round0b: before **0**, after **0**. The single subset timeout is the unchanged grouped gross-profit workload.
- Broader replay maximum process RSS: **942556 KiB** (GNU time), below the 14 GB budget. Execution keeps one resident shop.
- Fixed-spec replay proves executor/repair changes. The new prompt and token floor were not tested through fresh model generation because network access is disabled. Truncations inside a string/value remain invalid specs; no missing entity or comparator is guessed.
- A few previously correct unanswerable outputs become abstentions under the stricter proof requirement (including three stock-in-big-units samples with no canonical stock table). This is reported rather than preserving untyped missing-table exceptions as answers.
- Results, per-measure/answer-type breakdowns, reason histograms, and raw execution/evaluation evidence are under `artifacts/task08/{before_500,after_500,before_round0b,after_round0b}/`. Original run and canonical files are unchanged.
- The workspace Git directory is read-only. Commit is made on named branch `task08-answer-policy` in a local temporary checkout and exported to `artifacts/task08-answer-policy.bundle`. Nothing is pushed. The pre-existing untracked `docs/TASK_06_round0_fixes.md` is excluded.

## Files changed

- `canon/headers.py`
- `docs/TASK_08_results.md`
- `engine/capabilities.py`
- `engine/catalog.py`
- `engine/core.py`
- `engine/errors.py`
- `engine/measures.py`
- `engine/period.py`
- `engine/query.py`
- `engine/repair.py`
- `engine/vector.py`
- `nlu/integration.py`
- `pipeline/execution.py`
- `pipeline/prompt.py`
- `pipeline/run.py`
- `pipeline/vote.py`
- `scripts/engine_debug.py`
- `tests/test_answer_policy.py`
- `tests/test_pipeline.py`
- `tests/test_round0_fixes.py`
