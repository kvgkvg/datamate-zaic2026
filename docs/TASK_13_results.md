# TASK 13 results

Train labels are used only for calibration and diagnostics. No released public reference file was read and no evaluation of the released public set was run. No model generation/downloads or canonical rebuilds. Replays execute one shop at a time with workers=1.

## Implementation

- Optional `compare_to` supports previous, same_period_last_year, before_tet, morning and price_increase (n/new_price). The engine resolves windows and enforces coverage. Price events use the first recorded rise to a price; both quantity windows exclude cancelled/returned orders.
- Relative previous month/week is anchored to the target period. Month-to-date clips the preceding month at the same day. Existing WTD, YTD, Tết and afternoon defaults remain rulebook windows. Explicit date ranges remain explicit.
- Temporal replay preserves stored ranges for anchored N-day wording; a prefix comparison no longer consumes the later target month. New structured baselines retain ownership of their baseline.
- Ordered `outputs` evaluate independent scalar measure/period/filter children. `series` computes complete calendar month/week/day periods in asc/desc order. Inventory big units retains [whole, base-unit remainder]. Child failures propagate rather than returning partial lists.
- Popularity now ranks base-unit quantity instead of distinct orders. Scalar/group ties use code ascending. `rank.by=code` expresses a filter-only list; expiry lists sort each item by earliest expiry and deduplicate before top-k; lot tables retain lot rows.
- Prompt schema, catalog and replay accept optional constructs while preserving old specifications. Provenance is a conservative dependency flag from canonical derivation rules, not proof every selected row was derived. Entity confidence is the minimum winning-sample resolution score.

## Calibration

Leave-one-shop-out group k-fold: fit thresholds on the other 29 train shops, then apply to the held-out shop. Thresholds never use held-out-shop labels. Compare type, type+provenance, and type+provenance+entity strata; unseen strata abstain. Higher thresholds and simpler models win ties. Choose the model by pooled OOF PA. That model selection leaves some optimism; this is not an untouched final test estimate.

Selected model: **type**. Candidate OOF PA: `{"type": 0.5843333333333334, "type_provenance": 0.5843333333333334, "type_provenance_entity": 0.5833333333333334}`.

| Mode | N | Correct | Wrong | Abstain | PA | Coverage |
|---|---:|---:|---:|---:|---:|---:|
| in_sample | 3000 | 2083 | 330 | 587 | 0.584333 | 80.43% |
| out_of_fold | 3000 | 2083 | 330 | 587 | 0.584333 | 80.43% |

| Shop | N | In-sample PA | OOF PA |
|---|---:|---:|---:|
| biz_101 | 40 | 1.0000 | 1.0000 |
| biz_102 | 119 | 0.8235 | 0.8235 |
| biz_103 | 119 | 0.6639 | 0.6639 |
| biz_104 | 119 | 0.7059 | 0.7059 |
| biz_105 | 119 | 0.1429 | 0.1429 |
| biz_106 | 119 | 0.2185 | 0.2185 |
| biz_107 | 40 | 0.9750 | 0.9750 |
| biz_108 | 119 | 0.8571 | 0.8571 |
| biz_109 | 118 | 0.4831 | 0.4831 |
| biz_110 | 40 | 1.0000 | 1.0000 |
| biz_111 | 118 | 0.7119 | 0.7119 |
| biz_112 | 118 | 0.5508 | 0.5508 |
| biz_113 | 40 | 0.9750 | 0.9750 |
| biz_114 | 40 | 0.9500 | 0.9500 |
| biz_115 | 118 | 0.8559 | 0.8559 |
| biz_116 | 118 | -0.1356 | -0.1356 |
| biz_117 | 118 | 0.4746 | 0.4746 |
| biz_118 | 118 | 0.5339 | 0.5339 |
| biz_119 | 118 | 0.6695 | 0.6695 |
| biz_120 | 118 | 0.6525 | 0.6525 |
| biz_121 | 118 | 0.2712 | 0.2712 |
| biz_122 | 118 | 0.6441 | 0.6441 |
| biz_123 | 118 | 0.3305 | 0.3305 |
| biz_124 | 118 | 0.3729 | 0.3729 |
| biz_125 | 40 | 0.8250 | 0.8250 |
| biz_126 | 40 | 0.9500 | 0.9500 |
| biz_127 | 118 | 0.6186 | 0.6186 |
| biz_128 | 118 | 0.6780 | 0.6780 |
| biz_129 | 118 | 0.8051 | 0.8051 |
| biz_130 | 118 | 0.6356 | 0.6356 |

Per-type tables are grouped by train label type, including wrong predicted types and abstentions in the denominator.

| Type | N | In correct/wrong/abstain | In PA | OOF correct/wrong/abstain | OOF PA |
|---|---:|---|---:|---|---:|
| boolean | 23 | 9/6/8 | 0.1304 | 9/6/8 | 0.1304 |
| date | 145 | 117/20/8 | 0.6690 | 117/20/8 | 0.6690 |
| list | 193 | 57/55/81 | 0.0104 | 57/55/81 | 0.0104 |
| number | 1884 | 1375/166/343 | 0.6417 | 1375/166/343 | 0.6417 |
| percent | 578 | 448/51/79 | 0.6869 | 448/51/79 | 0.6869 |
| string | 88 | 51/12/25 | 0.4432 | 51/12/25 | 0.4432 |
| table | 19 | 0/11/8 | -0.5789 | 0/11/8 | -0.5789 |
| unanswerable | 70 | 26/9/35 | 0.2429 | 26/9/35 | 0.2429 |

## Error classification

The local TASK 12 artifacts contain 49 wrong candidate lists whose train label is list: 47 string lists and 2 numeric lists. There are also 17 list candidates with another label type. Thus the spec’s “49 wrong string lists” is a slightly different cohort. All 49 are individually audited in `artifacts/task13/errors_before.jsonl`; all candidate errors, including type mismatches, are retained.

List axes below overlap. “Ordering only” means identical membership under official string aliases with a different order; it does not prove a tie. No alias-only failure is asserted: official accepted aliases already count as correct. No tie-only cause is established without criterion-level evidence. Empty lists are flagged under k/membership, not automatically claimed to be a wrong requested k.

```json
{
  "wrong_candidates": 66,
  "old_policy_wrong": 0,
  "old_policy_correct": 0,
  "gold_types": {
    "list": 49,
    "table": 11,
    "number": 5,
    "string": 1
  },
  "recovered_candidates": 25,
  "gold_list_cohort": 49,
  "axes_nonexclusive": {
    "membership_or_metric": 46,
    "distinct_orders_instead_of_base_qty": 31,
    "tie_cause_unproven": 47,
    "k_or_empty_membership": 4,
    "walkin_identity_filter": 8,
    "ordering_only": 1,
    "service_goods_filter": 1,
    "numeric_outputs_missing": 2
  }
}
```

Percent diagnostics distinguish event-day collapse, MTD windows, wrong relative MoM baselines, shift scope/operation and residual canonical/filter mismatches. The 199 raw percent candidate errors and the old-policy accepted errors below use different denominators. Residuals are not attributed to rounding, returns or signs without independent evidence. Engine sales already excludes entire returned orders and computes (target−baseline)/baseline. A negative sign is retained for decreases. Existing canonical/profile amount and quantity gaps remain; no alternate return or sign policy is selected to fit labels.

```json
{
  "wrong_candidates": 199,
  "old_policy_wrong": 173,
  "old_policy_correct": 333,
  "gold_types": {
    "percent": 190,
    "number": 4,
    "unanswerable": 3,
    "list": 2
  },
  "recovered_candidates": 118,
  "families": {
    "share_or_other": 24,
    "year_on_year": 1,
    "price_effect": 68,
    "month_to_date": 57,
    "shift": 9,
    "month_on_month": 40
  },
  "causes": {
    "filter_measure_or_canonical_review": 24,
    "window_or_canonical_review": 1,
    "event_window_collapsed_to_day": 59,
    "baseline_or_target_window": 53,
    "shift_scope_baseline_or_operation": 9,
    "baseline_equals_target": 20,
    "baseline_anchored_to_as_of_or_wrong_month": 16,
    "canonical_or_filter_residual": 8,
    "event_or_window_needs_regeneration_or_canonical_review": 9
  }
}
```

Recovery counts compare uncalibrated winning candidates on the same original error cohort; they are not coverage or OOF PA.

## Public label-free statistics

| Shop | Answered | Abstain | Failure reasons |
|---|---:|---:|---|
| dev_001 | 61 | 26 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Cần một chiều ngày: 1; Không tìm thấy thực thể chắc chắn: 7; Kiểu dữ liệu không phù hợp phép so sánh: 3; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 3; Số đo chưa định nghĩa: share_of_total: 1; Thiếu chiều line_amount: 2; Tên thực thể không duy nhất: 1; vote_policy: 4; vote_tie: 1 |
| dev_002 | 34 | 7 | Không tìm thấy thực thể chắc chắn: 1; Tên thực thể không duy nhất: 3; vote_policy: 2; vote_tie: 1 |
| dev_003 | 92 | 37 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 2; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Không có tồn gốc tại ngày hỏi: 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 11; Kiểu dữ liệu không phù hợp phép so sánh: 1; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Số đo chưa định nghĩa: amount: 2; vote_policy: 16 |
| dev_004 | 55 | 41 | Bộ lọc ngày cần ngày ISO: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; Cần một chiều ngày: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 1; Không tìm thấy thực thể chắc chắn: 4; Kiểu dữ liệu không phù hợp phép so sánh: 2; Kết quả không phải một số: 3; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều nhóm: 1; Thiếu chiều product: 1; Thiếu chiều receipt_id: 5; Thiếu chiều unit: 1; Thiếu giờ tạo đơn: 5; Thiếu payments.amount: 3; Tên thực thể không duy nhất: 3; vote_policy: 5; vote_tie: 2 |
| dev_005 | 60 | 27 | Bộ lọc ngày cần ngày ISO: 2; Không tìm thấy thực thể chắc chắn: 7; Thiếu chiều line_amount: 3; Tên thực thể không duy nhất: 3; ValueError: Membership filter requires scalar values: 1; vote_policy: 10; vote_tie: 1 |
| dev_006 | 65 | 46 | Cần một chiều ngày: 1; Không tìm thấy thực thể chắc chắn: 5; Kết quả không phải một số: 2; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 2; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 1; Số đo chưa định nghĩa: debt_remaining_at_end: 1; Thiếu bảng tồn kho: 6; Thiếu chiều base_unit: 1; Thiếu chiều nhóm: 1; Thiếu lots.received_date: 6; ValueError: Scalar filter requires one value: 1; vote_policy: 16; vote_tie: 2 |
| dev_007 | 47 | 13 | Thiếu bảng tồn kho: 2; Thiếu giờ tạo đơn: 5; vote_policy: 6 |
| dev_008 | 59 | 40 | JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 6; Kiểu dữ liệu không phù hợp phép so sánh: 4; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu bảng tồn kho: 3; Thiếu chiều line_amount: 3; Thiếu giờ tạo đơn: 3; vote_policy: 15; vote_tie: 1 |
| dev_009 | 21 | 0 | none |
| dev_010 | 51 | 8 | vote_policy: 8 |
| dev_011 | 25 | 15 | Không tìm thấy thực thể chắc chắn: 4; Tên thực thể không duy nhất: 4; vote_policy: 7 |
| dev_012 | 16 | 34 | Cần tên bảng other_*: 2; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 1; KeyError: 'table': 2; Không tìm thấy thực thể chắc chắn: 12; LLM unanswerable chưa được kiểm chứng: 7; Thiếu chiều staff_id: 3; Tên thực thể không duy nhất: 3; vote_policy: 4 |
| dev_013 | 32 | 25 | Bộ lọc ngày cần ngày ISO: 1; Cần tên bảng other_*: 2; Không tìm thấy thực thể chắc chắn: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều line_amount: 3; Thiếu chiều registered_date: 2; Tên thực thể không duy nhất: 2; vote_policy: 12; vote_tie: 1 |
| dev_014 | 31 | 32 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 1; Không tìm thấy thực thể chắc chắn: 9; LLM unanswerable chưa được kiểm chứng: 4; Thiếu chiều line_amount: 1; Tên thực thể không duy nhất: 3; vote_policy: 11; vote_tie: 1 |

Public questions: **649/1000 answered**, 351 abstentions. Samples: 3641/5000 answered. These are coverage diagnostics only; public accuracy is unknown.

Predicted public types (label-free): `{"abstain": 351, "boolean": 4, "date": 30, "list": 21, "number": 406, "percent": 147, "string": 27, "unanswerable": 14}`. Full per-shop question/sample reasons: `artifacts/task13/public_stats.json`.

## Cloud regeneration needed

- Price effects lacking valid explicit windows or identifying the date by the first price rise: qty_sold_base + compare_to price_increase, n and optional new_price. Stored anchored date ranges can replay; invented dates/counts require regeneration.
- Numeric month/week/day series (old→new or explicitly reversed): series. Arbitrary stated periods, COD then cash and other payment/measure breakdowns: ordered outputs. Grouped month labels cannot stand in for numeric lists.
- Inventory whole/remainder questions whose old plan is a scalar/table: stock_in_big_units + list. Existing correct plans replay.
- MTD/MoM/QoQ/YoY/Tết and afternoon-versus-morning questions with absent/reversed/malformed target or baseline: compare_to with the appropriate kind. Correct existing windows replay without generation.
- Filter-only and expiry lists whose old plans omit sorting/grouping/top-k, and named rankings that request accompanying values: regenerate rank.by=code or correct measure/group/rank and table output. Correct base-quantity popularity plans benefit immediately.

No local LLM calls were made. Regeneration is for cloud execution by the task owner.

## Reproduction and verification

`bash scripts/task13_replay.sh` copies identical TASK 12 specs (SHA-256 recorded), re-executes train, votes, fits train/group-OOF calibration, then sequentially re-executes public and applies the train fit. `.venv/bin/python -m scripts.task13_report` writes this report and diagnostic JSON. Originals remain unchanged.

Full suite: 198 tests passed with `.venv/bin/python -m unittest discover -s tests`; see `artifacts/task13/tests.log`. The existing suite includes synthetic evaluator fixtures in temporary directories; those do not access the released public set. Synthetic regressions cover clipped partial periods, full-month targets, WTD/YTD, price-rise windows with cancelled/returned orders, shifts/Tết, ordered numeric outputs, inventory remainder, expiry dedup, code ties, base-quantity popularity, structured-baseline replay and conservative calibration strata.

Execution source hashes are in `artifacts/task13/source_hashes.json`; `optional_guard.json` records a final validation guard affecting only new compare_to plans. None of the 20,000 stored samples uses that construct, so their replay branch is unchanged.

Commit/bundle details: `artifacts/task13/commit.txt`. A portable recovery bundle is `artifacts/task13/task13.bundle`. Replay outputs and diagnostics remain under ignored artifacts paths.
