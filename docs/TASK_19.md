# TASK 19: General tables beyond sales (industry-agnostic path)

## Why (grounded ONLY in the problem statement, model limits, train and public)

- **The problem statement covers more than shops.** It also names teachers (grades, attendance), clinics (patient visits, medicine batches), HR (timesheets), cooperatives (yields, input costs), commune offices (household statistics), open GSO data and data warehouses.
- **The rulebook gains industries with each split:** train §6 has 3, public §6 has 6. The hidden test will very likely contain industries and table kinds that train and public don't have.
- **The current canon is sales-centric.** A shop with no sales table fails validation (`fatal_sales_data`), and then every question for it abstains. This is a structural limit and has nothing to do with any particular test.
- **Model limits:** Qwen3-14B with a 32k context. Public already had prompts above 32k, where stage F fell back to an empty result. Every prompt therefore needs a hard token budget.

## Hard rules

- Use only train and public data and documents. NEVER read `/home/kvgkvg/Documents/ZAIC/private_test_v2` or `/home/kvgkvg/Documents/ZAIC/claude_ref`, and never read submission_gold.jsonl.
- Don't create rules for industries, shops, columns or values. Industry knowledge must come from the README, the headers and data, and the rulebook given at runtime, whichever sections it has.
- Unit tests may use small SYNTHETIC fixtures of the kinds the problem statement names (a grade book, a timesheet, an expense book, a clinic visit log). Keep them generic.
- Only cloud runs may use models (vLLM Qwen3-14B). Run local steps one shop at a time (14 GB RAM). No polling; give an ETA.

## Phase 1: Robustness and no hard sales dependency

1. **Token budget for every LLM prompt** (profiler A–F, repair, gen). Count tokens with the Qwen tokenizer files only; download no weights. If those files aren't available locally, use a conservative char/3 estimate. Budget: 28k input. When over budget, reduce deterministically:
   - group sources that share a header signature (repeated monthly/class/sheet copies) into one group, while keeping the list of real source names;
   - sample fewer rows;
   - truncate long cells.

   The LLM must never invent source names. Validate every source name against the inventory, and add a repair round that lists the valid names.

   Audit train and public: how many prompts are over 32k or 28k today, and how many after the change.
2. **Canon without a sales requirement.** Each logical table becomes a typed, tidy table. Store:
   - column semantic types: date, datetime, money, quantity, count, percent, entity_id, entity_name, category, text, boolean;
   - units;
   - a one-line meaning per column, from the README or profiler;
   - provenance.

   The existing sales canon stays as an optional enrichment when a sales role exists. A missing role must never fail the whole shop. Validation failures should drop or flag only the affected table or column, and record that.
3. **Generic ingestion robustness.** Audit train and public raw data mechanically for these classes and fix only the ones with real evidence:
   - summary or total rows inside data, detected numerically: the row's value equals the sum of other rows in its sheet, month or group, and the row has no entity;
   - repeated header rows;
   - mixed date formats in one column;
   - dates without a year, with the year resolvable from sheet or file context or a sibling datetime column;
   - abbreviation or alias sheets used by other sheets.

   Report evidence counts per class from train and public. The same checks also guard the existing sales path.
4. Measure the current sales path on train (LOSO OOF, baseline 0.674333) and public (stats only, no labels). Phase 1 must not regress train.

## Phase 2: General query path (GQ)

1. **A closed, JSON-schema query language over typed tables.** Grammar-constrained with vLLM; no `uniqueItems`. It covers:
   - table selection and joins on declared or verified keys;
   - filters (eq, in, range, contains, date window relative to as_of_date, using the existing rulebook time semantics);
   - derived columns: arithmetic and conditionals over columns, with typed safety;
   - group_by and aggregates (sum, count, count_distinct, avg, min, max, first, last);
   - having, order and top-k with the rulebook tie rules;
   - composition: ratio, percent, diff or pct_change between two sub-queries, plus series;
   - output typing to the official answer types.

   Execution is deterministic on pandas or DuckDB. Validation is strict: an unknown column means abstain.
2. **Prompt contents:**
   - the README;
   - a typed column profile with a few sample values;
   - the rulebook common sections (§1–5, §7–10, trimmed to budget);
   - the §6 industry section(s), chosen by the LLM at profile time from the runtime rulebook's headings. Never hardcode a mapping; if no section fits, use none.

   Few-shot examples come from the train exemplar bank, re-expressed in GQ by executing and checking them against train answers.
3. **Routing and voting.** Generate both the existing QuerySpec and GQ samples, and vote on executed answers. Calibration features include the path and the agreement between paths. Fit calibration on train only (LOSO).
4. **Evidence that GQ generalizes,** on train and public only:
   - (a) the GQ-only path on train questions, LOSO OOF;
   - (b) combined OOF, which must be ≥ the Phase 1 train OOF;
   - (c) on public, how many shops and questions now produce answers that previously abstained.

   Also add a synthetic non-sales fixture suite with hand-computed answers as an end-to-end check. Use canned LLM outputs in tests.
5. GQ needs cloud generation. Write `scripts/task19_cloud.py`. It must:
   - be resumable;
   - upload a partial checkpoint to release 454238327 every 20 min and a final one at the end;
   - use a 50-minute budget per sandbox;
   - include an input-packaging helper for train and public.

   Claude launches it.

## Deliverables

- `docs/TASK_19_results.md`: audit counts, token budget before and after, Phase 1 OOF, the Phase 2 design, and an ETA for the cloud run.
- Tests pass (`.venv/bin/python -m unittest discover -s tests`).
- Commits on main, pushed with GH_TOKEN from .env via GIT_ASKPASS. If the push fails, leave a bundle at `artifacts/task19/task19.bundle`.
- Phase 1 can be delivered and committed before Phase 2.
