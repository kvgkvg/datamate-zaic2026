# TASK 06 — local round-0 replay

Both evaluations use the same 3,000 stored specs across all 30 train shops. No regeneration, network access, model downloads, public gold access, or shop-specific rules. Canonical shops are loaded sequentially.

Command (before and after):

```sh
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/train_round0b
```

Baseline source commit: `4e29c75f892abe8eeb8828d7b90cff54c1a529cb`.

Stored-spec SHA-256: `899a84b22046538d0f0d9d28b1cfe527eb3af67c7c9c8484984f955b5020df34`.

| Replay | Correct | Wrong | Abstain | PA |
|---|---:|---:|---:|---:|
| Before | 242 | 1070 | 1688 | -0.276000 |
| After | 211 | 482 | 2307 | -0.090333 |

C/W/A means correct / wrong / abstain. Groups are taken from the original stored measure and evaluation answer type, unchanged between replays.

## Per measure

| Group | Before C/W/A | After C/W/A |
|---|---:|---:|
| avg_order_value | 6/55/114 | 6/43/126 |
| avg_purchase_price | 0/0/6 | 0/0/6 |
| busiest_day | 0/0/25 | 1/0/24 |
| cancel_rate | 0/16/118 | 9/8/117 |
| cancelled_order_count | 3/7/85 | 4/8/83 |
| channel_revenue | 0/1/4 | 0/0/5 |
| channel_share | 0/1/23 | 0/1/23 |
| customer_group_revenue | 0/10/22 | 0/5/27 |
| customer_group_share | 0/8/51 | 0/4/55 |
| debt_age | 0/0/2 | 0/0/2 |
| debt_collected | 1/2/23 | 1/1/24 |
| debt_outstanding_at | 0/0/30 | 1/17/12 |
| delivery_batches | 0/3/12 | 0/2/13 |
| distinct_customers | 0/15/10 | 0/2/23 |
| gross_profit | 0/2/11 | 0/1/12 |
| ingredient_revenue | 0/0/3 | 0/0/3 |
| invalid | 0/0/50 | 0/0/50 |
| most_popular_item | 0/3/45 | 0/7/41 |
| net_profit | 0/0/3 | 0/0/3 |
| new_debt | 0/2/2 | 0/2/2 |
| order_count | 94/41/45 | 79/35/66 |
| orders_per_customer | 0/1/4 | 0/0/5 |
| other_tables | 0/25/18 | 1/3/39 |
| payment_method_revenue | 0/1/4 | 0/1/4 |
| payment_method_share | 0/1/9 | 0/1/9 |
| price_increase_effect | 0/11/8 | 0/14/5 |
| price_on | 0/64/10 | 19/17/38 |
| purchase_total | 0/1/2 | 0/0/3 |
| qty_sold_base | 1/46/108 | 5/23/127 |
| returned_order_count | 0/0/1 | 0/0/1 |
| revenue | 87/325/680 | 82/228/782 |
| rx_share | 0/1/6 | 0/2/5 |
| shift_revenue | 0/7/9 | 0/6/10 |
| size_revenue | 0/3/7 | 0/2/8 |
| staff_best_seller | 0/0/5 | 0/0/5 |
| stock_at_end | 0/33/0 | 0/30/3 |
| stock_in_big_units | 3/5/2 | 3/3/4 |
| stock_value | 0/5/1 | 0/2/4 |
| supplier_ranking_money | 0/0/1 | 0/0/1 |
| unanswerable | 47/370/93 | 0/0/510 |
| unsold_items | 0/1/18 | 0/12/7 |
| weekday_average_revenue | 0/4/18 | 0/2/20 |

## Per answer type

| Group | Before C/W/A | After C/W/A |
|---|---:|---:|
| boolean | 0/3/20 | 0/1/22 |
| date | 0/50/95 | 1/7/137 |
| list | 0/55/138 | 0/17/176 |
| number | 191/719/974 | 197/373/1314 |
| percent | 0/200/378 | 9/80/489 |
| string | 0/32/56 | 0/2/86 |
| table | 0/10/9 | 0/1/18 |
| unanswerable | 51/1/18 | 4/1/65 |

## Fixes (requested priority order)

1. Recursively require every schema property and make optional properties nullable without dropping enums. Parse raw saved content again before validation, repair explicitly encoded month/day dates, remove unknown model keys, restore nullable defaults, and log repair actions. Missing month values without an encoded date remain invalid; no date is inferred from gold or a question.

5. Honor explicit entity parameters and resolve recorded sale-line products when no catalogue exists. Preserve order/product fields when line values are null, use recorded base-unit evidence and indexed unit conversions, infer omitted output shapes from registry semantics, support ranked item lists/date rankings, and keep numeric collection/table values JSON-safe. Index payments by order and compute customer AOV rankings with grouped reductions. Other-table access accepts canonical `other:` names and explicit undated all-data aggregation, preserving duplicate records. Reject SQL-like or conflicting query instructions instead of silently ignoring them.

2. The reported missing-order-date case had sale dates preserved in `lines.x_ngay` but no date column in `orders`. Recover dates generically from explicit sale-date extensions/timestamps when all records for that order agree; retain missing/conflicting dates as missing. Apply the same promotion during future canonical builds. Never substitute delivery/payment dates.

6. Replace pooled shop execution with one resident shop worker and a 20-second deadline around each complete question exchange. Kill and reap a stuck/crashed worker, emit an abstention, reload only that shop, and continue. Shop startup has a separate bounded timeout. The diagnostic runner uses the same isolation path.

3. Treat LLM unanswerable as an unverified vote: abstain unless a supported capability probe independently fails or calibration explicitly sets `allow_llm_unanswerable=true`. Promote unambiguous product group/category and other explicit attributes from supplementary catalogues, both in the loader and future canonical builds, so summaries expose them.

4. Add generic prompt examples for pct_change, diff, and share_of_total; a null compare_period means the engine’s previous(period). Reject percent output for an absolute measure without a comparison/share operation. Prompt/schema generation gains are not measured by this fixed-spec replay.

## Verification and remaining limits

All 136 offline tests passed. Nine new synthetic regressions cover schema/default repair, entity parameters, answer shapes, date restoration and conflicts, attribute promotion, unanswerable/calibration, percent consistency, and recovery after timeout, crash, and partial pipe output. The existing no-PyArrow fixture now also converts pandas 3 Arrow-backed values and axis labels to plain objects before hiding PyArrow.

Repaired samples: 1048; repair actions: 1112.
Before timeouts/worker failures: 25. After timeouts/worker failures: 0.

Wrong cases, engine evidence, original specs, and evaluation references are in `artifacts/debug/<measure>.jsonl`; the complete replays are `artifacts/debug_before/results.jsonl` and `artifacts/debug/results.jsonl`. Per-action repair counts are in `artifacts/debug/repairs.json`. These local evaluation artifacts are excluded from Git.

The original model still emits missing or incorrect periods, unsupported operations, and wrong measures. Undated stock snapshots cannot establish inventory at a requested date; missing canonical amounts cannot safely be invented. Those limitations remain visible in the tables and wrong-case dumps. Revenue status exclusions, whole-order returns, and as-of cutoffs retain their rulebook semantics and synthetic regression coverage.

The final replay took 101.5 seconds versus 675.4 seconds before. List/string/table answer types still have no correct cases in this fixed-spec replay: inspected cases use wrong measures/periods, omit grouping/output contracts, or contain fabricated table payloads. Synthetic tests separately verify the formatter and collection behavior. No question-text repair is used.
