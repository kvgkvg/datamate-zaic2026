# Deterministic rulebook engine

Only canonical tables are inputs. No raw-shop parsing, question text, shop IDs,
network access, or gold answers are used. `canon/` owns ingestion, grouped-cell
fill, status normalization, duplicate sale-line removal, and topping splitting.
Non-order tables retain duplicate rows.

```python
from engine import Shop, execute
from engine.catalog import render_catalog

shop = Shop.load('/path/to/canonical/shop', as_of='2026-03-10')
result = execute(shop, {
    'measure': 'qty_sold_base',
    'period': {'kind': 'this_month'},
    'group_by': ['product'],
    'rank': {'order': 'desc', 'k': 3},
    'output': {'type': 'list'},
})
print(result.to_dict())
print(render_catalog(shop))
```

`Shop(tables, as_of=..., data_start=..., data_end=...)` accepts DataFrames,
canonical Pydantic rows, or lists of dictionaries. Coverage defaults to the range
of observed transaction/snapshot dates. Supply explicit bounds when the release
provides a broader known coverage window. `as_of` defaults to the latest observed
date; question execution should always pass the question's as-of date.

`PeriodSpec` and `QuerySpec` validate plans with Pydantic. `resolve` returns an
inclusive `Period`; `previous` implements rulebook comparisons. Weekdays use
Monday=0. Shift/hour/weekday accept a nested `within` period, defaulting to the
specified day or as-of day. Tết uses `../train/calendar.csv`; `calendar_path` can
be supplied to `resolve` or `execute` for another released calendar. `this_month`
compares to the same dates of the previous month, clamped to month end. Explicit
`last_month` means the full preceding month. Future records are hidden by views,
while status is always taken from the canonical order.

Each registry entry exposes Vietnamese description, required tables/fields,
output kind, default aggregation, and its function. `evaluate(name, shop,
period, filters, **params)` exposes the unformatted measure for composition and
raises `Unanswerable` on missing evidence. `execute` returns either a
`Result(value, type, evidence)`, `Unanswerable(reason)`, or `Abstain(reason)`.
`Ambiguous` is an abstention with scored candidates. Invalid plans raise Pydantic
validation errors. A zero denominator is unanswerable.

Filters use canonical field names, including joined `product`, `category`,
`base_unit`, `customer` (identity key), and order fields. Operators are
`eq/ne/gt/ge/lt/le/in/not_in/contains`. Entity mentions are `{dim, text}` objects;
resolution uses accent-insensitive RapidFuzz scores and abstains on close matches.
Actual customer identity keeps accents and digits, ignores punctuation/case/space,
and keeps a separate phone as part of the key when codes are absent.

`params` supplies measure arguments such as `unit`, `ingredient`, `size`, `n`,
`new_price`, or `shift`. Supplier/payment/channel/group ranking aliases aggregate
through `group_by`. Use `compare_op='share_of_total'` for a filtered revenue share
whose denominator includes service fees and walk-ins. `rank.by` can use another
registered scalar measure. Ties use canonical codes ascending. Table columns
start with grouping dimensions, followed by measure names in the desired order.
Collection tables can select canonical record columns (`name`, `lot_id`,
`expiry`, `qty_remaining`, etc.). Expiry name lists deduplicate products and sort
by their earliest qualifying expiry; tables retain separate lots.

Inventory requires an exact-day snapshot or a complete stock ledger with a known
snapshot/running-balance anchor. It never reconstructs inventory from purchases
and sales alone. Lots require received quantity and complete sale allocations,
or an explicit `qty_remaining` extension with its exact `as_of` date. Lot units
must be canonical base units, including `unit_cost`. Debt uses the payment ledger;
`paid_at_order` fills an initial payment only when no same-day ledger receipt is
present, avoiding double-counting. Refunds are not debt collections.

Industry tables retain their canonical `other_*` names and extension columns.
`other_tables` takes `table`, `date_field`, `field`, and
`aggregation=sum/count/distinct/average`, supporting dated warranty, repair,
trade-in, installment, and membership records without shop-specific logic. It
preserves duplicate records. Domain-specific calculations can compose those
aggregations through structured queries; unknown concepts stay unanswerable.
Installment orders and payments must already be canonical debt orders/payments;
unknown raw extra columns are never guessed to be debt transactions.

Run the synthetic tests offline:

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_engine*.py' -v
```

Tests cover all registry entries and period kinds, real released Tết calendar
boundaries, canonical manifest loading, comparisons, identity, rankings,
formatting, capability failures, and as-of state. The loader supports canonical
Parquet and pickle manifests. The current environment lacks a Parquet backend;
its real-file integration test exercises the canonical pickle fallback.

TASK 13 adds optional structured comparisons and numeric lists. `compare_to`
accepts `{"kind":"previous"}`, `same_period_last_year`, `before_tet`, `morning`,
or `{"kind":"price_increase","n":14,"new_price":5200}`. Do not also supply
`compare_period`. The price-effect target must be `qty_sold_base`; `period`
selects the event date, and the engine expands the two inclusive N-day windows.
An omitted price is allowed only when the selected product/period has one rise.
Repeated rises to the same price select the first rise. Outside-data windows
remain unanswerable. Relative `last_month`/`last_week` comparisons resolve from
the target; explicit date-range comparisons keep their stated bounds.

For multiple numbers, use `outputs: [{measure, period, filters}, ...]`. Each
child inherits the parent period and filters; its optional filters are added.
Results preserve the stated order. For consecutive periods, use
`series: {measure, unit: "month"|"week"|"day", count, end, order: "asc"|"desc"}`.
The end date identifies the final calendar period. Ascending order means oldest
first. Month/week periods are complete calendar periods, with future records
still hidden by as_of. Do not combine outputs/series with comparisons or group
rankings; scalar child failures propagate. `stock_in_big_units` already returns
`[whole large units, remainder in base units]`.

Named popularity is base-unit quantity. `rank.by="code"` explicitly sorts a
filter-only grouped list by canonical code ascending. Other measured rankings
sort by criterion (descending by default), with canonical code ascending on ties.
