# TASK 07 — offline temporal and revenue results

The same 3,000 stored round-0 specs were replayed across all 30 train shops, one resident shop at a time. Gold was read only by the replay evaluator. No generation, network access, model download, or shop-specific production rule was used. The stored model source is Qwen3-14B (<15B).

Baseline commit: `cc58db9`. Stored-spec SHA-256: `899a84b22046538d0f0d9d28b1cfe527eb3af67c7c9c8484984f955b5020df34`.

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/train_round0b --output-dir artifacts/task07/before
# Apply TASK 07 changes, then:
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/train_round0b --output-dir artifacts/task07/after
```

| Replay | Correct | Wrong | Abstain | PA |
|---|---:|---:|---:|---:|
| Before | 211 | 482 | 2307 | -0.090333 |
| After | 824 | 724 | 1452 | 0.033333 |

PA = (correct − wrong) / all samples. C/W/A below means correct / wrong / abstain. Measure groups use the original stored measure; answer types use evaluation references.

## Per measure

| Group | Before C/W/A | After C/W/A | Before PA | After PA |
|---|---:|---:|---:|---:|
| avg_order_value | 6/43/126 | 75/64/36 | -0.2114 | 0.0629 |
| avg_purchase_price | 0/0/6 | 3/0/3 | 0.0000 | 0.5000 |
| busiest_day | 1/0/24 | 6/5/14 | 0.0400 | 0.0400 |
| cancel_rate | 9/8/117 | 105/5/24 | 0.0075 | 0.7463 |
| cancelled_order_count | 4/8/83 | 76/9/10 | -0.0421 | 0.7053 |
| channel_revenue | 0/0/5 | 0/3/2 | 0.0000 | -0.6000 |
| channel_share | 0/1/23 | 2/18/4 | -0.0417 | -0.6667 |
| customer_group_revenue | 0/5/27 | 0/14/18 | -0.1562 | -0.4375 |
| customer_group_share | 0/4/55 | 3/15/41 | -0.0678 | -0.2034 |
| debt_age | 0/0/2 | 0/2/0 | 0.0000 | -1.0000 |
| debt_collected | 1/1/24 | 21/1/4 | 0.0000 | 0.7692 |
| debt_outstanding_at | 1/17/12 | 1/18/11 | -0.5333 | -0.5667 |
| delivery_batches | 0/2/13 | 0/12/3 | -0.1333 | -0.8000 |
| distinct_customers | 0/2/23 | 0/2/23 | -0.0800 | -0.0800 |
| gross_profit | 0/1/12 | 5/2/6 | -0.0769 | 0.2308 |
| ingredient_revenue | 0/0/3 | 0/2/1 | 0.0000 | -0.6667 |
| invalid | 0/0/50 | 0/0/50 | 0.0000 | 0.0000 |
| most_popular_item | 0/7/41 | 8/20/20 | -0.1458 | -0.2500 |
| net_profit | 0/0/3 | 1/1/1 | 0.0000 | 0.0000 |
| new_debt | 0/2/2 | 0/4/0 | -0.5000 | -1.0000 |
| order_count | 79/35/66 | 107/26/47 | 0.2444 | 0.4500 |
| orders_per_customer | 0/0/5 | 0/3/2 | 0.0000 | -0.6000 |
| other_tables | 1/3/39 | 1/4/38 | -0.0465 | -0.0698 |
| payment_method_revenue | 0/1/4 | 0/4/1 | -0.2000 | -0.8000 |
| payment_method_share | 0/1/9 | 0/7/3 | -0.1000 | -0.7000 |
| price_increase_effect | 0/14/5 | 0/14/5 | -0.7368 | -0.7368 |
| price_on | 19/17/38 | 19/21/34 | 0.0270 | -0.0270 |
| purchase_total | 0/0/3 | 0/1/2 | 0.0000 | -0.3333 |
| qty_sold_base | 5/23/127 | 49/46/60 | -0.1161 | 0.0194 |
| returned_order_count | 0/0/1 | 0/1/0 | 0.0000 | -1.0000 |
| revenue | 82/228/782 | 329/318/445 | -0.1337 | 0.0101 |
| rx_share | 0/2/5 | 3/3/1 | -0.2857 | 0.0000 |
| shift_revenue | 0/6/10 | 4/8/4 | -0.3750 | -0.2500 |
| size_revenue | 0/2/8 | 0/4/6 | -0.2000 | -0.4000 |
| staff_best_seller | 0/0/5 | 3/0/2 | 0.0000 | 0.6000 |
| stock_at_end | 0/30/3 | 0/30/3 | -0.9091 | -0.9091 |
| stock_in_big_units | 3/3/4 | 3/3/4 | 0.0000 | 0.0000 |
| stock_value | 0/2/4 | 0/2/4 | -0.3333 | -0.3333 |
| supplier_ranking_money | 0/0/1 | 0/1/0 | 0.0000 | -1.0000 |
| unanswerable | 0/0/510 | 0/0/510 | 0.0000 | 0.0000 |
| unsold_items | 0/12/7 | 0/12/7 | -0.6316 | -0.6316 |
| weekday_average_revenue | 0/2/20 | 0/19/3 | -0.0909 | -0.8636 |

## Per answer type

| Group | Before C/W/A | After C/W/A | Before PA | After PA |
|---|---:|---:|---:|---:|
| boolean | 0/1/22 | 0/10/13 | -0.0435 | -0.4348 |
| date | 1/7/137 | 6/29/110 | -0.0414 | -0.1586 |
| list | 0/17/176 | 2/67/124 | -0.0881 | -0.3368 |
| number | 197/373/1314 | 687/470/727 | -0.0934 | 0.1152 |
| percent | 9/80/489 | 113/131/334 | -0.1228 | -0.0311 |
| string | 0/2/86 | 7/12/69 | -0.0227 | -0.0568 |
| table | 0/1/18 | 0/1/18 | -0.0526 | -0.0526 |
| unanswerable | 4/1/65 | 9/4/57 | 0.0429 | 0.0714 |

## Temporal coverage and agreement

- At least one main temporal match: **2810/3000 (93.67%)**.
- Exactly one main with confidence ≥0.9: **2649**. Multiple independent main periods do not trigger an override.
- Resolved tagger/LLM period agreement: **538/1224 (43.95%)**; disagreements: **686**.
- **1425** unique-main samples have an invalid or unresolvable original LLM period and are excluded from the agreement denominator. Coverage includes every train question, even when the stored JSON is malformed.
- Agreement compares inclusive start/end, shift/hour and weekday constraints, after syntax repair of the original model period but before question overrides. Equivalent day and singleton date_range periods agree. Shop bounds come from canonical loading; lunar dates come from the supplied calendar.
- Applied temporal overrides: `{"period": 2382, "compare_op": 1, "compare_period": 1}`.
- Added entity filters: `{"product": 134, "category": 78, "customer": 11, "staff_id": 0}`.
- Ambiguous question mentions caused **16** abstentions. Fuzzy matches require partial_ratio ≥90, word boundaries, a strong whole-name score, and a clear longest identity; existing constraints are retained.

## Implementation and diagnosis

- Added a general chat lexicon (93 entries), NFC/lowercase/space normalization, contextual numeric k and sentence-final z/v, and domain diacritic restoration. Phrase rules protect ambiguous Vietnamese words such as doanh thu and hôm nay.
- Added temporal rules, normalized-text spans, confidence and main/compare/cutoff roles. Shift, weekday and hour qualifiers wrap their base period. Month-to-date comparisons clamp to the previous month; YoY shifts the same interval; Tết uses the supplied lunar calendar.
- Prompts now include the original question, normalized question and resolved “Kỳ nhận diện” hints. Live execution and replay share the same temporal and entity correction path and log each correction.
- The vector join previously let completed line status override a returned order header. Header status/date/time now stay authoritative in both execution paths; explicit negative quantity, returned quantity and returned line status exclude the whole order from sales. Orders after as_of remain excluded, while recorded returns apply regardless of their recording date.
- Singleton date_range coverage already matched day semantics. The observed service-ledger failures were missing line_amount values in synthetic order-only lines, sometimes with repeated header/footer rows sharing an order ID. Their recorded order goods_total is now represented once per order at loading. Payable totals, shipping and order discounts are not substituted for line revenue. Detailed item/service lines retain their recorded values.
- Existing raw-signature canonical deduplication already implements §8. Its exact-duplicate/distinct-source and non-order duplicate regressions remain unchanged and pass.

## Evidence examples

| Shop / as_of / question | Before | After | Evaluation reference |
|---|---:|---:|---:|
| biz_128 / 2025-06-22 / dthu bữa nay | 24,101,000 | 23,513,000 | 23,513,000 |
| biz_128 / 2025-11-05 / hnay | 27,629,500 | 27,145,500 | 27,145,500 |
| biz_119 / 2025-07-30 / tuần trước ca chiều | 14,082,900 | 16,144,700 | 16,144,700 |
| biz_110 / 2025-12-16 / dthu bữa nay | missing line_amount | 7,105,500 | 7,105,500 |

## Verification, deviations and limits

- Baseline: 136 tests passed. Final: 144 tests passed, including accented/unaccented temporal patterns, comparison windows, invalid/ambiguous dates, prompt hints, malformed month rescue, entity ambiguity, product/category/customer/staff filtering, header authority, partial returns, future-order exclusion and singleton ranges. Existing duplicate and process-isolation regressions pass. `git diff --check` passes.
- Both full replays have zero timeouts. Full results, wrong-case dumps, per-group counts, temporal statistics and logs are under `artifacts/task07/{before,after}/`; these evaluation artifacts are excluded from Git.
- No scope deviation. Necessary implementation detail: high-confidence temporal replacement occurs after syntax repair and before final QuerySpec validation, allowing missing/invalid model period fields to be repaired; other invalid fields remain validation failures. engine/period.py and the canonical builder remain unchanged because the diagnosed faults belong to sales loading/joining and question interpretation.
- Wrong answers can increase when previously invalid model periods become executable. Unsupported measures/parameters, malformed JSON, missing canonical facts, entity ambiguity, and multiple independent main periods remain visible as errors or abstentions. Fixed-spec replay does not measure the quality impact of the new LLM prompt; no new model calls were made.
- Workspace .git is read-only. The implementation is committed on branch `task07-temporal-revenue` in a local temporary checkout and exported to `artifacts/task07-temporal-revenue.bundle`. Nothing was pushed. The unrelated pre-existing untracked TASK_06 spec was left untouched.
