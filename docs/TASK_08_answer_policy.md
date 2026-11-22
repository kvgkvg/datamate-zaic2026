# TASK 08 — Answer policy (unanswerable vs abstain), engine gaps, generic phrase patterns

Experiment (train subset of 500, Qwen3-14B, thinking OFF chosen: 119 C / 243 W vs ON 92 / 232,
and ~4x faster). Local run: `artifacts/runs/exp_think_off/{specs,exec,pred_train}.jsonl`.
Re-execute locally with scripts/engine_debug.py (adapt it to read this run) — canon for train
shops is in artifacts/canon/.

## 1. Policy: engine/code failures are ABSTAIN, never unanswerable
In exec.jsonl many wrong answers are `unanswerable` produced by our own limitations:
"Thiếu line_amount" (28), "Chiều không hỗ trợ phân giải: period/shop/customer_name" (50),
"Thiếu orders.order_date" (10). Train truth: only 2.3% are unanswerable. Rule:
- Unanswerable only with a typed reason: `period_outside_data` (period entirely outside
  [data_start, data_end]) or `info_not_recorded` (the shop profile shows the needed concept is
  not recorded in ANY source, e.g. no gender/address column, no staff field) — decided from
  the profile/capabilities, not from an engine exception.
- Everything else (unsupported dim, missing derived field, engine exception, ambiguous entity,
  invalid spec) → abstain with a reason code. Keep reason codes in exec rows for calibration.

## 2. Canon/engine gaps
- line_amount missing → derive = qty × unit_price − line_discount (when those exist), or
  goods_total for single-line orders; record derivation. Same for qty_base via conversions.
- Still "Thiếu orders.order_date" for some shops — find which and fix (e.g. order_ts present,
  date only on lines).
- Dimension aliases: customer_name→customer, product_name/product→product, staff_name→staff,
  category_name→category; dims `period`/`shop` in filters are meaningless → drop them.
- Boolean filters (is_rx=false → non-prescription revenue) must work; value "false"/"true"
  strings coerced.
- Fix `ValueError: Lengths must be equal` (19) and spec JSON truncation (13 JSONDecodeError:
  raise max_tokens for non-thinking to 1024 and make parsing tolerant).
- delivery_batches, stock_at_end with product filter, ingredient_revenue returned None/0 in the
  sample — verify against train answers in the subset and fix generically.

## 3. Generic phrase patterns (prompt + deterministic repair; derived from rulebook wording)
- "ngày/tháng/tuần/giờ/mặt hàng/khách/nhân viên/nhà cung cấp nào ... nhất" → group_by that dim +
  rank(desc|asc, k=1) on the measure; output date/date_month/string/number(hour) accordingly.
  Repair: output date + no group_by → group_by day, rank desc k=1 by measure.
- "top N / N ... nhiều nhất" → rank k=N, output list (or table if the question asks for values).
- "trung bình mỗi đơn / giá trị trung bình một đơn" → avg_order_value (not revenue+ratio).
- "chiếm bao nhiêu %, đóng góp bao nhiêu % doanh thu" + group/category/product → share_of_total
  using revenue with that filter (not customer_group_share unless it's a customer group).
- Put these as short rules in the system prompt and as synonyms in catalog descriptions.

## 4. Measure
Replay the 500-question run before/after; report C/W/A, PA, and the reason-code histogram of
abstain/unanswerable. Then also replay artifacts/runs/train_round0b (3000, old specs) for a
broader check. HARD RULES as before. Commit locally (bundle w/ named branch). No push.
