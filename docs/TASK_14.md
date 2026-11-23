# TASK 14 — Round 3 regression: multi-value constructs over-used, truncated JSON

## Evidence (train_r3 / public_r3, generated with the TASK 13 prompt at 7fafcee)
- Train PA collapsed to 0.006 and public to 0.001: nearly everything abstains.
- Of 15,000 train specs:
  - 9,954 have `outputs` with exactly 1 element;
  - 2,269 have 2 elements and 791 have 3 or more;
  - only 5 have no `outputs`.
- Relation to `output.type`:

  | outputs length | output.type | count |
  |---|---|---:|
  | 1 | number | 7,440 |
  | 2 | percent | 1,167 |
  | 1 | percent | 1,079 |
  | 2 | number | 767 |
  | 1 | list, gold is list | only 331 |

  The model fills `outputs` because the structured schema makes every property required (nullable). It treats the array as the normal way to state the measure.
- The engine then returns lists, and the vote and calibration abstain on everything. All thresholds in `calib.json` are at 1.01.
- 1,981 of 15,000 responses (13%) are invalid JSON, nearly all truncated at about 2,000–3,000 characters with `max_tokens` 1024 and pretty-printed JSON.
- Other errors: "Multi-value plans require scalar children" (1,557), "Choose outputs or series" (314), "compare_to requires a comparison operation" (162).

## Fix (generic, schema semantics; no question special-casing)
1. **Canonicalize multi-value plans before validation (engine/query side).**
   - `outputs` or `series` is honored only when `output.type == "list"`. Decide whether `table` qualifies by checking the rulebook formats.
   - Otherwise, a 1-element `outputs` is merged into the top-level plan wherever top-level fields are null or empty; the top-level fields win when both are set. Multi-element `outputs` are dropped for scalar output types.
   - A 1-element `outputs` with `output.type == list`, where the child is a scalar measure, stays a 1-element list (the rulebook says one element is still an array).
   - Nested children that are not scalar get the same canonicalization recursively. "Choose outputs or series" becomes: prefer `series` when `unit`/`count` are set, otherwise `outputs`.
   - `compare_to` without `compare_op`: infer the op from `output.type` (percent → pct_change, number → difference) only when the question family is a comparison. Use generic cues already in nlu if available; otherwise leave the error.
   - Log each canonicalization as a `repairs` entry so calibration features can see it.
2. **Replay** the stored r3 specs with the new code: exec and vote into `artifacts/runs/train_r3_t14` with `--leave-shop-out`, and into `public_r3_t14`. Calibrate with the leave-one-shop-out calibrator. Report OOF PA and compare per type with train_r2_t13 (0.584).
3. **Prompt and schema for the next generation:**
   - The prompt must say explicitly that `outputs` and `series` are **null unless the answer is a list of several values**.
   - Move `outputs` and `series` after `output` in the schema property order, so the model decides the type first.
   - Make JSON compact: check whether vLLM `structured_outputs` with a whitespace-free grammar is possible, or ask for compact JSON. Raise the default `--max-tokens` to 2048.
   - Add a unit test that renders the schema and checks the property order.
4. **Exemplar bank (STaR round):** write `scripts/build_bank.py` (or extend the existing builder) to rebuild the bank from **correct** train specs across runs, after canonicalization:
   - prefer r3_t14 specs that use the new constructs correctly (correct list answers through `outputs`/`series`, correct `compare_to` percent answers);
   - fall back to earlier runs for other questions;
   - one shape per question, keeping `business_id`.

   Output `artifacts/exemplars/bank_v2.jsonl` and report its counts by construct.

## Rules
- Same as before: generic, train labels only for analysis, never read `submission_gold.jsonl`, and no public eval.
- One shop at a time locally; no model downloads. Use `.venv/bin/python`. Tests: `.venv/bin/python -m unittest discover -s tests`.
- Write `docs/TASK_14_results.md` and commit (or bundle under `artifacts/task14/`).
