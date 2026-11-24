# TASK 16b results

Stage F requests have been regenerated; **the cloud job has not been launched**. The collector now survives unusable shops and salvages independently valid convention entries. All **253 unit tests pass**, including 10 new synthetic regression tests. Delivery: `artifacts/task16b/task16b.bundle`, with prerequisite HEAD `6bc1c73fb7727feaa54ab7af8e06e77bb3fc10ab`.

This follow-up uses only existing profiler responses, mappings, inventories and bounded source samples. No `submission_gold.jsonl` was opened, no public evaluation was performed, and no local model was downloaded or run. Runtime logic contains no shop-specific rules. The referenced `docs/TASK_16.md` is absent in this checkout; `docs/TASK_16_results.md` and the implementation at the requested base commit supplied the prior-task context.

## Analysis of every returned response

Machine-readable evidence: `artifacts/task16b/response_analysis.json`, its `.collect.log`, and `analysis_summary.json`. Reproduce without modifying profiles:

```bash
.venv/bin/python -m scripts.task16b_analyze \
  --requests artifacts/profiler/F/requests_v1.jsonl \
  --responses artifacts/profiler/F/responses_v1.jsonl
```

There were **88 requests**, requesting **176 choices** across 44 shops. The returned **83 request records contain 165 choices**. Of those choices, **149 are parseable JSON objects** and **16 fail JSON parsing** (mostly unterminated strings or incomplete structures). At least one choice parses in **78 of the 83 returned records**. **Zero choices, and thus zero records, pass the original complete convention validator.** Every parseable choice has an invalid grain section.

The missing requests are the sample and reference requests for biz_119 and biz_120, plus the sample request for dev_006, matching the reported five timeouts. This is descriptive evidence only; no runtime special cases were introduced for these shops.

The following counts apply the **original validator at the base commit**, before the stricter reference and pattern checks. Shape validation is Pydantic validation; reference validation also checks table/column names, regex compilation, inheritance keys and capture counts. Missing/null/empty sections are valid defaults, so the nonempty counts distinguish useful declarations from empty success. Choices that fail JSON parsing cannot validate any section.

| Section | Nonempty choices | Shape valid /149 | Reference valid /149 | Nonempty reference valid | Records with a reference-valid choice /83 |
|---|---:|---:|---:|---:|---:|
| grain | 149 | 147 | 0 | 0 | 0 |
| row_kinds | 119 | 149 | 65 | 35 | 49 |
| alias_tables | 103 | 149 | 81 | 35 | 56 |
| multi_value_columns | 81 | 149 | 96 | 28 | 60 |
| composite_columns | 72 | 149 | 97 | 20 | 64 |
| adjustment_links | 70 | 123 | 105 | 26 | 65 |

Failure observations overlap; these counts describe choices, not distinct shops:

- **148** contain the spurious grain nesting `{table: {grain: {grain, key, revenue}}}`. Pydantic often accepts its shape because `grain` is treated as a column name; reference validation then rejects it. Some outer identities are source filenames, role names or grain labels instead of mapped logical tables.
- **32** contain raw-only source header names in grain keys; **3** mix those with canonical names. Other sections also invent canonical fields, extra names, or logical tables. First-error reference failures by section are respectively **147, 84, 68, 53, 44, 18** in the table's order.
- **21** use a regex such as `^$` as a row-kind column name. **33** contain empty or common universal pattern strings, including `""` and `.*`. The original validator checked regex syntax, allowing nonselective rules when references happened to be valid.
- **22** contain composite objects nested under `pattern`, rather than a column identity. **8** composite sections reach a capture-count mismatch as their first reference-validation error.
- **26** adjustment sections fail shape validation because source and target key arities differ. **2** grain sections fail shape/required-key validation.

Observation scans intentionally count recognizable structural forms; they are not an exhaustive semantic classification of all invented references. Detailed per-choice section statuses are in the analysis JSON. Recorded usage sums to 344,182 completion tokens and 1,169,435 prompt tokens; usage alone does not establish which constraints the cloud server enforced.

## Request schema and generation

`canon/convention_io.py` defines a separate Stage F wire schema. Runtime `Conventions` and saved profiles retain their established representation. All six wire sections are required arrays, with `[]` for no convention:

```json
{
  "grain": [{"table": "sales", "column": "line_amount", "grain": "order", "key_columns": ["order_id"], "revenue": true}],
  "row_kinds": [],
  "alias_tables": [],
  "multi_value_columns": [],
  "composite_columns": [],
  "adjustment_links": []
}
```

Row-kind predicates are arrays of `{column, pattern}` entries. Multi-value and composite entries likewise carry explicit table and column identities; composite `pattern` is always a string. Objects forbid extra properties, fields are required, grain/kind/operation/allocation values are enums, and arrays are bounded. Order/ticket grain requires a nonempty grouping key; inheritance fields require an invoice key.

Column enums contain **only actually mapped canonical fields and stable `x_*` names for columns mapped as extras**. They exclude raw headers, unused canonical fields and phantom extra names. References use a shared shop-wide actual-column enum, avoiding repeated per-table branches that would inflate long-shop prompts. Collection additionally checks every reference against its selected table and checks adjustment key arity. Composite component names and the alias category destination are new output names, so they remain strings. Shared column/table enums use `$defs`/`$ref` to keep schemas compact; schema structure has constant size apart from those enums.

The saved v1 requests already contain `extra.structured_outputs.json`; they were not missing that transport option. Their arbitrary nested maps failed to constrain identities and nesting usefully. The replacement uses the same vLLM `structured_outputs: {json: schema}` transport as QuerySpec generation, with closed, constrained entry objects. `llm.remote_runner.Transport` already forwards these options to all supported HTTP transports, so no runner changes are needed. Whether the old cloud server enforced its schema cannot be proven from response records alone.

**Thinking is disabled for F**, with **max_tokens=4096 per choice**, instead of 8192 with thinking enabled. No local inference was needed to justify removing reasoning overhead: the failures concern structure and references, and guided decoding now constrains those directly. The prompt requests concise explicit conventions and omits ordinary default grain declarations. The sample/reference counts remain 3/1; other profiler stages retain their settings. This bounds generation work and removes the reported reasoning overhead; it cannot guarantee absence of infrastructure timeouts. Cloud decoding compatibility and actual timeout rates remain to be checked by the authorized subsequent cloud run.

## Robust collection

Collection accepts both the new flat wire representation and valid legacy maps. Each entry is independently converted to runtime form, shape-checked and reference-checked. A bad grain, pattern, composite, alias or adjustment declaration does not discard valid neighbors. Ambiguous nesting and raw-to-canonical name guesses are rejected rather than repaired speculatively.

Rejected sections do not vote as empty sections against valid sections from other samples. Voting runs per section over usable evidence; an invalid combination of otherwise valid leaves falls back to the last independently valid section. Reject warnings and existing unusable-sample confidence counters provide diagnostics. If every sample for a shop is absent, unparseable or unusable, F warns and returns all-empty convention sections, continuing with other shops. Other stages retain their existing zero-sample failure behavior, and stale-mapping protection remains active.

The reference validator now rejects unknown/unmapped column references and nonselective row-kind patterns using generic text probes and empty-match checks under the same case-insensitive `re.search` semantics as execution. This catches `""`, `.*`, `^.*$`, `.+`, bare anchors and zero-width matches inside ordinary text. An explicit `^$` predicate on a real column remains valid for a missing cell; `{"^$": ""}` is rejected because its column is invalid and its pattern is empty. Probe screening is conservative validation, not a proof of arbitrary regex language equivalence.

An in-memory collection of the complete archived run now completes for **all 44 shops**, with nonempty conventions for **20** and empty conventions for **24**. **39** old choices retain some valid nonempty evidence under the new checks; **110** parseable choices have only rejected declarations, besides the **16** JSON failures. Nonempty section salvage counts are grain 0, row kinds 11, aliases 3, multi-value 16, composites 9, adjustments 14. These are structural salvage results, not claims of convention correctness or answer-quality improvement. No collected profile was saved.

## Prepared artifacts and Claude handoff

Prepared locally using `.venv/bin/python -m canon.run stage F`, with the existing bounded real-row sampling. There are **88 requests / 176 choices / 44 shops**:

- `artifacts/profiler/F/requests.jsonl`
- `artifacts/profiler/F/batch/requests.jsonl`
- `artifacts/profiler/F/batch/contexts.jsonl`

The old response file is now `artifacts/profiler/F/responses_v1.jsonl` (83 records, byte-identical archive). Old requests are `requests_v1.jsonl`; old job metadata is `responses.job_v1.json`. Active `responses.jsonl` and `responses.job.json` are absent, preventing accidental collection or pulling of v1 as the new run. Hashes are recorded in `artifacts/task16b/v1_manifest.json` and `verification.json`. All existing profile JSON files remain byte-identical after preparation.

The proposed launch command is **correct**. Claude should run it from this checkout after applying the delivered code:

```bash
.venv/bin/python -m canon.run stage F --launch --remote-dir /marimo/work/shop_profiler_task16b
```

The CLI re-prepares the batch before launch and appends `F_<timestamp>` beneath that remote directory, using the existing cloud runner and `qwen3-14b` server. The command above was **not executed**. After the cloud job completes:

```bash
# Pull using the new responses.job.json written by launch, then collect:
.venv/bin/python -m canon.run stage F --collect --pull
# If the new responses have already been pulled locally, use instead:
.venv/bin/python -m canon.run stage F --collect
```

Preserve existing profiles before that collection for the changed-profile comparison described in TASK 16. Rebuild/replay/evaluation are outside this follow-up and were not run.

## Verification and delivery

Required full suite: `.venv/bin/python -m unittest discover -s tests` — **253 passed**, under the existing process-wide prohibited-file audit guard. Log: `artifacts/task16b/tests_final.log`. The 10 new tests use synthetic fixtures for nested grain/composite shapes, raw and unmapped references, degenerate row patterns, section and entry salvage, missing/all-failed requests, valid empty sections, stale mappings, invalid vote combinations, schema round trips and batch-option preservation. `git diff --check` passes. Prepared batch reconstruction, schema/options and unchanged profile/archive hashes are checked in `verification.json`.

Initial estimate: 35–45 minutes, with intended status checkpoints at 15/30/45 minutes. The local work completed ahead of that estimate; completed test/preparation results were retrieved for verification, without a cloud launch or periodic job polling.

The bundle is created and verified using a temporary writable clone, leaving the workspace `.git` untouched. It contains the code, synthetic tests, analysis script and this report; ignored request/response/log artifacts remain in the shared workspace, matching TASK 16's delivery convention. Bundle path: **`artifacts/task16b/task16b.bundle`**. Base, resulting commit, branch and verification are recorded in `artifacts/task16b/commit.txt`; the bundled path list is `artifacts/task16b/bundle_files.txt`.
