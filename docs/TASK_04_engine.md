# TASK 04 — Rulebook engine (semantic layer) + query spec

## Evidence from the PoT baseline (public, Qwen3-14B, raw data)
PA −0.235 (21 correct / 256 wrong / 723 abstain). 45% execution errors (wrong column names,
"38,000"-style numbers, Vietnamese dates); of the 277 programs that ran, only 8% were right:
cancel counts = 0 (status not recognised), walk-in not excluded from customer rankings,
undefined concepts answered instead of unanswerable, expiry lists ignoring stock, wrong
period arithmetic. => A small model must NOT re-implement rulebook semantics per question.
Design (semantic layer: GROUND 2608.26157, dbt SL; tool library: ToolLibGen 2510.07768;
small-model decomposition: 2601.03137): the LLM only maps the question to a structured spec;
a deterministic engine implements every rulebook concept once, on canonical tables (TASK 03).

HARD RULES: no per-shop logic; no question-text matching in the engine; the engine reads the
rulebook concepts (encoded once, generically) and canonical tables only. Industry rules are
generic functions keyed by capability (e.g. "lots table exists"), never by shop id.

## 1. `engine/period.py` — period resolver (pure, exhaustively unit-tested)
PeriodSpec (pydantic): kind ∈ {day, date_range, week, this_week, last_week, month, this_month,
last_month, quarter, year, ytd, last_n_days, tet, before_tet, until_end_of_day(as-of state),
all_data, shift(morning/afternoon), weekday(X) within period, hour}, with fields (date, start,
end, month, year, quarter, n, lunar_year). Implements rulebook §2 exactly: month/quarter without
year → this year unless after today then previous year; this_month = 1..today and its
comparison = previous month same day-count (clamp to month end); weeks start Monday; last_week
full Mon–Sun; last N days includes today; Tết window from calendar.csv (23/12 lunar of Y−1 to
10/1 lunar of Y, inclusive), before-Tết = same number of days immediately before; ranges
inclusive; "quá/hơn/trên/dưới N" exclusive vs "từ N trở lên" inclusive (as a Comparator type).
`previous(period)` for growth/compare. Records after as_of are invisible except order status.
Data-coverage check: period entirely outside [data_start, data_end] → Unanswerable.

## 2. `engine/core.py` — canonical views
`Shop.load(canon_dir)`; `eligible_orders(period)` (not cancelled, not returned, by order date,
≤ as_of); `all_orders(period)` (for cancel rate); lines joined with orders, `is_goods`
(non-goods/service-fee lines excluded from item rankings/counts but included in revenue and in
category-share denominators); qty_base; customer identity per §3 (customer_id if shop has codes;
else normalized name: case/space/punctuation-insensitive, phone kept as part of identity,
different digits/letters ⇒ different customer); walk-in excluded from customer rankings/counts,
included in totals.

## 3. `engine/measures.py` — one function per rulebook concept, registry with metadata
Each measure: name, Vietnamese description (copied/paraphrased from rulebook), required
capabilities (tables/fields), output kind (money/count/qty/percent/date/name), default
aggregation. Minimum set: revenue, order_count, cancelled_order_count, cancel_rate,
returned_order_count, avg_order_value (round half-up to đồng), qty_sold_base (optional unit
filter: only products whose base unit is that unit), distinct_customers, new_customers,
orders_per_customer, gross_profit (revenue − Σ qty×line cost), cogs, net_profit (minus expenses
of month), purchase_total, purchase_count, avg_purchase_price (qty-weighted), supplier ranking
by money / by receipt count, debt_outstanding_at(date) (order payable − payments ≤ date, >0,
excludes COD/marketplace, walk-in counted in total but not in per-customer table), debt_age,
new_debt, debt_collected, stock_at_end, stock_value (stock × catalogue cost), out_of_stock items,
stock_in_big_units [whole, remainder], unsold_items (sold before period, not in period),
price_on(product, day) (unit price per base unit before line discount, includes
cancelled/returned lines), price_increase_effect, expiring_lots(N days) + cost value at lot
price, nearest_expiry_lot, rx_share / revenue by active ingredient (exact ingredient string),
size M/L (name ends with (M)/(L), case-insensitive), delivery batches in month, shift revenue,
hourly peak (number = start hour), busiest day (most orders), loyal customer (most distinct
purchase days), big spender (highest AOV, ≥3 orders), most-cancelling customer, most popular
item (in most orders), hardest-working staff (most working days), staff best seller (by
revenue), payment-method / channel / customer-group revenue and shares.
Generic "other_tables" access for industry extras (warranty, repairs, trade-in, installments,
members) as measures over those tables when their capability exists.

## 4. `engine/query.py` — QuerySpec + executor + formatter
QuerySpec: measure, period, compare_period (optional) + compare_op {diff, pct_change, ratio,
share_of_total}, filters [{dim, op, value(s)}], group_by, rank {order: desc/asc, k, by measure},
threshold {comparator, value}, output {type: number/percent/date/date_month/string/list/table/
boolean, columns[]}, entity mentions (raw strings to be resolved).
Entity resolution: fuzzy match (accent-insensitive, rapidfuzz) of mentioned names/codes against
canonical products/categories/customers/staff/suppliers/ingredients; return candidates with
scores; ambiguous → raise Ambiguous (caller abstains).
Executor returns `Result(value, type, evidence)` or Unanswerable(reason) or Abstain(reason).
Formatter: money int (round half-up), percent 2dp, other averages 2dp, date YYYY-MM-DD or
YYYY-MM, list order rules (§9: measure desc, ties by code asc; filter-only lists by code asc;
expiry lists by earliest expiry then code), tables {columns, rows} with entity name first.

## 5. Tests
Unit tests for every period kind (incl. leap years, month-end clamp, Tết from calendar.csv)
and every measure on small synthetic canonical tables written in the tests. Do NOT use
answers.jsonl or gold in tests. Provide `engine/catalog.py` that renders the measure/dim/period
catalog as compact Vietnamese text for prompts (used in TASK 05).

Report: time estimate first, files, test results. Commit locally (bundle if .git read-only).
No push (Claude pushes).
