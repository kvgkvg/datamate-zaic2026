# TASK 13 — Comparison windows, multi-value answers, list ordering, honest calibration

## Evidence (train_r2_t12, train labels only; public is scored 0.11 and stays untouched)
- **percent**: 164 wrong on train. Among confident wrong answers, 107 are `revenue` and 63 `qty_sold_base` comparisons, with errors far too large for rounding. Samples:
  - "Từ đầu tháng này đến hết hôm nay ... so với cùng kỳ tháng trước": gold −0.41, predicted −50.69. The baseline uses the whole previous month instead of days 1..d.
  - "Hiệu ứng tăng giá" (N days from D vs the N days before D): gold 3.25, predicted −94.81.
  - Month-over-month: gold −6.82, predicted −13.39.
- **list**: 0 correct after calibration (threshold "never").
  - Before thresholds, string lists are 31 exact-correct vs 49 wrong.
  - Numeric multi-value questions are never produced as lists. Examples: "dthu 3 tháng liền nhau kết thúc ở tháng 6/2025 ... mỗi tháng" and "dthu đơn COD và đơn TM mỗi loại bao nhiêu". They come out as `number`, `date` or `table`.

## Rulebook semantics to implement in the engine (train/rulebook.md §1–§3, §formats)
1. **Comparison baseline windows**, as an explicit `compare_to` construct resolved by the engine, not the LLM:
   - "Tháng này" vs the previous month uses the **same day count**: days 1..d of the previous month, clipped at month end.
   - Same for week-to-date and year-to-date where the rulebook defines them.
   - "Hiệu ứng tăng giá": D is the first date the price-list price rises above the previous price. Compare base-unit qty over N days from D (inclusive) with the N days immediately before D, excluding cancelled and returned orders in both windows.
   - Tết vs "trước Tết": the same number of days immediately before 23 tháng Chạp, using `calendar.csv`.
   - "Ca chiều vs ca sáng": the baseline is ca sáng.
   - Generic MoM/QoQ and "tháng trước, cùng kỳ năm trước": verify on train where the current errors come from (partial periods, returns, sign).
2. **Multi-value answers**: let the QuerySpec express an ordered series or breakdown, e.g. `outputs: [{measure, period|filter}, ...]` or `series: {measure, unit: month|week|day, count, end}`. The engine returns a list **in the order the question states**, e.g. "từ tháng cũ đến tháng mới", or "COD rồi TM". Also cover the rulebook "tồn theo đơn vị lớn" `[nguyên, lẻ]` format. Extend the prompt schema and catalog descriptions accordingly. The LLM chooses the construct; the engine computes it.
3. **List ordering and tie rules** (rulebook §Danh sách): top-k sorted descending by the question's criterion. For "liệt kê" with a measure, sort by measure descending with ties broken by code ascending. By expiry date, the earliest expiry per item first, ties by code. Without a measure, sort by code ascending. Check the 49 wrong string lists on train and classify the causes (ordering, ties, k, entity naming or alias, filter).

## Honest calibration
Fit thresholds with **group k-fold by shop** on train: fit on the other shops, apply to the held-out shop, and report the out-of-fold PA. Keep in-sample PA too for comparison. Consider adding features beyond vote share:
- answer type;
- whether the answer depends on a derived canonical field (TASK 12 provenance);
- the entity-resolution confidence.

Use a simple model, e.g. per-(type, provenance) thresholds or a small logistic regression, and choose it by out-of-fold PA.

## Rules
- Generic semantics from the rulebook only; no shop or question special-casing.
- Train labels are allowed for analysis. Never read `submission_gold.jsonl`, and do not run public eval.
- One shop at a time locally (14 GB RAM); no model downloads. Use `.venv/bin/python`. Tests: `.venv/bin/python -m unittest discover -s tests`.
- Spec changes in the prompt schema need new LLM generations. Existing stored specs must still replay; new constructs are optional fields. Report which question families need regeneration, and Claude will run them on the cloud GPU.

## Deliverables
- Re-exec `artifacts/runs/train_r2_t13` from `train_r2_t12` specs (the engine-side fixes apply without regeneration where the spec already carries the info).
- Re-exec `artifacts/runs/public_r1_t13` from `public_r1_t12` specs; report label-free stats only.
- Report:
  - train PA in-sample and **out-of-fold by shop**;
  - per-type tables;
  - the error classification for list and percent.
- Write `docs/TASK_13_results.md`, commit (or bundle under `artifacts/task13/` if `.git` is read-only), and keep the full suite green.
