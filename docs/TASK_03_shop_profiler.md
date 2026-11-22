# TASK 03 — LLM shop profiler + generic canonical builder

Why: every shop exports the same business concepts with different files/columns/values.
The README describes each column in a small controlled vocabulary ("mã đơn", "ngày bán",
"thành tiền sau giảm", "số lượng đã đổi ra đơn vị cơ bản" ...) and a "Quy ước" section
describing encodings (returns as negative qty / return-qty column / status / note text; debt;
stock snapshot vs ledger; unit-conversion table or inline README list; fill-down blanks).
Papers: LLMatch / schema matching with LLMs (2407.11852) — decompose into source selection,
column matching, value mapping; give enough but not too much context; validate by execution.

HARD RULES: no per-shop code or shop-specific column names in code. All shop knowledge comes
from README + inventory at runtime via the LLM, cached in `artifacts/profiles/<shop>.json`.
The canonical vocabulary below is derived from rulebook concepts (allowed).

## 1. Canonical schema (`canon/schema.py`, pydantic + docstrings in Vietnamese+English)
Tables (all optional except orders/lines; unknown => table absent => capability false):
- orders: order_id, order_date, order_ts, status{completed,cancelled,returned,delivering},
  customer_id, customer_name, customer_phone, customer_group, is_walkin, payment_method
  {cash,transfer,ewallet,cod,debt,card,other}, channel, is_marketplace, staff_id, staff_name,
  shift, table/area, goods_total, order_discount, shipping_fee, payable_total, paid_at_order,
  debt_remaining_at_end, due_date, note, source
- lines: order_id, line_no, product_id, product_name, unit, qty, qty_base, unit_price,
  line_discount, line_amount, cost_per_unit (sale-line cost, per sold unit), returned_qty,
  is_non_goods (service fee, voucher, points, shipping line), imei, extra{...}
- products: product_id, name, aliases[], category, base_unit, cost_base, price, is_rx,
  active_ingredient, brand, size, is_made_to_order, active
- unit_conversions: product key, unit, factor_to_base
- customers: customer_id, name, phone, group, address, gender, birthday, registered_date
- payments: order_id, pay_date, amount, method
- purchases (header+lines flattened): receipt_id, date, supplier, status, product, qty, unit,
  unit_price, line_amount, receipt_total, note
- stock: product, qty_base, as_of (snapshot) | stock_ledger: product, ts, delta, balance
- lots: lot_id, product, expiry, qty_in, unit_cost, received_date; line_lots: order_id,
  product, lot_id, qty
- price_history: product, effective_date, new_price, old_price
- expenses: date/month, category, amount
- deliveries: order_id, batch_no, delivery_date, driver
- other_tables: any source the LLM classifies as domain-specific (warranty, repairs, trade-in,
  installments, members, shift cash report, abbreviations...) kept as a cleaned DataFrame with
  LLM-written column descriptions, so later stages (program generation) can still use it.
Keep `extra` columns: every unmapped source column survives as `x_<slug>` with its README
description recorded in the profile.

## 2. Profiler (`canon/profiler.py`), decomposed small-model calls with JSON-schema guided output
(vLLM `guided_json` / `response_format: json_schema`; Qwen3-14B, thinking ON for these calls,
max_tokens 4096). Inputs per shop: README text, inventory JSON (columns, top values, examples).
 A. source roles: for each source pick role from the table list (+ "other:<label>"); also which
    sources are splits of the same logical table (_1/_2, per-year, per-month sheets) => union.
 B. column mapping per logical table: column -> canonical field | "extra" ; plus parse hints
    (date format/order dmy vs mdy, money format, qty-with-unit strings like "1 bao 25kg").
 C. value mappings: for every distinct value of status / note-like / payment / channel /
    walk-in-like columns (top values from inventory, full distinct list if <= 200), map to the
    canonical enum; return-detection method {status_value, negative_qty, returned_qty_col,
    note_text, separate_return_table}; walk-in tokens; fill-down columns (order-level fields
    blank on continuation lines).
 D. unit conversions: from a table (which columns) or from README bullet list (LLM extracts
    triples product/unit/factor; multi-level "hệ số ghi theo đơn vị ngay dưới" => chain).
 E. data range end date from README ("Dữ liệu có đến hết ...").
 Self-consistency: run each call with n=3 (temperature 0.6) + 1 greedy; field-level majority;
 record agreement ratio per field in the profile (`confidence`).

## 3. Builder (`canon/builder.py`) — deterministic, generic
profile + raw frames -> canonical tables (parquet if pyarrow available else pickle) under
`artifacts/canon/<shop>/`. Handles: union of splits, header offsets, fill-down within order
groups, money/number parsing (vi formats "38,000", "38.000", "1,5", text with đ/k), dates
(dd/mm/yyyy, "1 thg 6 2025", Excel serial, datetime, sheet-year for dates without year),
qty strings, exact-duplicate lines within the same order (count once, rulebook §8), joins
(orders<->lines<->customers/products by code, by name when no code), qty_base via
conversions, status from mapping, walk-in flag.

## 4. Validators (`canon/validate.py`) + repair loop
Checks with numbers reported: parse success ratio per mapped column (>0.98), status coverage
(every order has one of 4 statuses), line_amount ≈ qty*unit_price - line_discount (share of
rows within 1 dong), sum(lines) vs goods_total consistency when both exist, dates within
[first,last] README range, join coverage (lines->orders, lines->products), qty_base
availability. Failures -> one repair round: send the failing check + the offending profile
slice + examples back to the LLM, re-run builder. Write `artifacts/profiles/<shop>.report.md`.

## 5. Cloud integration
Use llm/batch.py (TASK 02) so all profiler calls for all 44 shops run as ONE batch per stage
(A for all shops, then B, then C/D/E...), detached with progress.log. Provide a CLI:
`python -m canon.run stage A|B|C|build|validate|repair --shops all` that prepares requests,
and `--collect` that ingests responses. Claude runs the cloud part; you can't reach it.
Provide a fake-LLM offline test that builds canonical tables for 3 shops from hand-written
profile JSON fixtures (fixtures live under tests/, they're test data not solver code).

## Report
Time estimate first. Then files, tests, and the exact CLI sequence for the Claude session.
Commit locally (if .git is read-only, write a bundle like TASK 02). No push.
