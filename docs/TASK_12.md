# TASK 12 — Close the train→public data-layer gap (label-free)

## Evidence (round 2, 2026-11-22)
- Train with leave-shop-out exemplars, calibrated: PA 0.442. Public (thresholds from train): PA 0.053.
- The exemplar leak was ruled out: leave-shop-out did not lower train.
- Exec failure rate is 38% of public samples vs 18% of train samples. Top public reasons:
  - `Thiếu line_amount`: 8.0% of public samples, from 4 shops (dev_004/012/013/014).
  - Entity not found: 7.4% (12 shops). Train: 3.7%.
  - Entity name not unique: 2.5%.
  - `ValidationError ... period`: 1.8% (10 shops).
  - `Thiếu giờ tạo đơn`, `Thiếu bảng tồn kho`, `Thiếu chiều staff_id/receipt_id`.
  - `TypeError: '>=' not supported between str and Timestamp` (dev_001).
- Answered-but-wrong answers concentrate in dev_001, dev_007 and dev_008 (unanimous votes, so the errors are systematic).

The train shops' canon was hardened partly by train-label error analysis (TASK 10). Public shops never got that, so the fixes must come from **label-free** signals that work on any unseen shop.

## Rules
- Generic code only: no shop ids, column names or values special-cased.
- Do NOT read `submission_gold.jsonl` and do not run public eval. Use public inputs and exec logs only.
- Heavy work one shop at a time (local RAM 14 GB). For shops over 300k raw rows, report them rather than build them.
- No model downloads.

## Work items
1. **Derived measures in canon.** When `line_amount` is absent, derive it from available fields in a documented precedence:
   1. qty × unit_price (− line discount if mapped);
   2. for single-line orders, the order total;
   3. otherwise leave it missing.

   Record provenance per shop. Same idea for qty_base (unit conversion) and order time when a datetime column holds the time. Before building, audit for every shop which canonical fields are missing although a raw column plausibly carries them (unmapped columns with time-like, money-like or id-like content). List the shops whose profile would need re-running on the GPU; do not run the LLM.
2. **Label-free consistency checks (self-supervision from the exports).** Raw exports carry redundancy: order totals vs line sums, the daily/subtotal rows TASK 11 now excludes, and summary sheets. Compute canonical aggregates and compare them with those embedded totals per shop. Report the mismatch rate and fix the generic builder causes (scale, duplication, joins, sign of returns/cancellations). Prioritize the shops with the most unanimous answered samples, but the fix must be generic.
3. **Entity resolution on unseen shops.** Analyse the not-found and not-unique mentions on public (label-free) and on train. Improve recall generically, for example:
   - accent-insensitive fuzzy matching with token-set similarity;
   - abbreviations and category words;
   - dropping the entity filter when the mention names a category or group that exists as a dimension.

   Keep abstain on genuine ambiguity.
4. **Engine robustness.** Fix the dtype TypeError (coerce dates at canon load) and the period ValidationError: tolerate or repair malformed period objects before validation, using generic repair rules.

## Deliverables
- Re-exec copies with the new code:
  - `artifacts/runs/public_r1_t12` (from `public_r1_t11` specs);
  - `artifacts/runs/train_r2_t12` (from `train_r2_lso`, run with `--leave-shop-out`).
- Report:
  - train PA after `pipeline.calibrate` on `train_r2_t12`;
  - label-free public stats: answered count and failure reasons, overall and per shop;
  - the consistency-check table before and after.
- Write `docs/TASK_12_results.md`, add unit tests, keep the full suite green (`.venv/bin/python -m unittest discover -s tests`), and commit (make a bundle if `.git` is read-only).
