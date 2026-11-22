# TASK 12 results

Public diagnostics use inputs, stored specifications and execution traces only. No public reference file was read and no public evaluation was run. No LLM generation or model downloads. Canon builds and replay execute one shop at a time; shops above 300,000 inventoried raw rows are skipped.

## Train calibration

PA = 0.488667
N = 3000; correct = 1887; wrong = 421; abstain = 692

`train_r2_t12` copies `train_r2_lso` specifications and re-executes with `--leave-shop-out --n 5 --workers 1`. `pipeline.calibrate` fits output-specific thresholds on train and applies them to both train and public. This PA is an in-sample calibration fit, not a held-out accuracy estimate.

## Generic changes and provenance

- Persist missing line amounts using qty × unit price minus mapped line discount; then the merchandise total of a single-line order; then its payable total. Multi-line amounts remain missing when arithmetic is unavailable. Recorded amounts keep precedence. Payable fallback includes any recorded order-level charges; it is never spread across items.
- Retain existing unit conversion precedence: recorded qty_base, explicit base-quantity profile, matching base unit, resolved conversion, then the rulebook base-unit default for undefined units. Unresolved/cyclic defined conversions remain missing. Per-shop counts and rules are in manifest diagnostics and `artifacts/task12/rebuild.json`.
- Preserve an explicit clock from a mapped order-date column as order_ts. Date-only cells never imply a recorded midnight. Per-shop clock availability, missing counts and precedence are retained in `after.json`. Unmapped clocks and other potentially missing fields are listed for re-profiling, not guessed.
- Exclude subtotal labels in any mapped or preserved raw column when product identity/quantity/unit price are absent. Retain embedded monetary totals as audit evidence. Repeated header filtering remains before fill-down.
- Exclude a single-cell annotation with an explicit note prefix in any raw column, before fill-down. Customer/unit/extra-column annotations otherwise become empty sale lines. Multi-cell records, including genuine sales with note text, remain intact.
- For separate header/detail profiles sharing the identical source and raw amount column, sum the detail amount into headers only when at least 95% of available detail rows independently agree with qty × price minus line discount. This repairs first-line-as-order-total aggregation without changing genuine order-total columns.
- Canonical dates normalize at Shop load. Row/vector date filters use typed ISO values; numeric canonical filters coerce numeric strings. Malformed ID/number comparisons and name-valued thresholds produce typed invalid-spec abstentions.
- Repair invalid redundant period bounds; clamp an explicit date-range end overflowing a month (day ≤31) to its actual month end, including nested/comparison periods. Explicit invalid query dates and shifts with no shift remain invalid. All repairs are traced.
- Existing accent-insensitive token-set matching, packaging initialisms, exact code/category precedence and conservative tie margins remain. Add explicit category/group-prefix routing only to an exactly matching recorded category, retaining a category filter. Ambiguous product variants still abstain.

## Consistency checks before and after

Cells show mismatches / compared orders (rate), using all recorded statuses and a tolerance of max(1 dong, 1e-5 × total). Incomplete line sums are excluded and counted in the JSON audit. Payable comparisons add mapped order discount and subtract mapped shipping; unmapped fees/taxes/discounts can still cause genuine non-equivalence. Checks do not infer missing monetary semantics or change signs to force agreement. Derived single-line fallback comparisons are not independent evidence. Newly derived amounts make some previously inapplicable checks applicable, so overall mismatch counts are not a paired cohort; inspect each shop’s numerator and denominator.

| Shop | Goods before → after | Adjusted payable before → after | Orphan lines before → after |
|---|---|---|---:|
| biz_101 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_102 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_103 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_104 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_105 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_106 | 0/78,847 (0.00%) → 0/78,847 (0.00%) | 7,947/78,847 (10.08%) → 7,947/78,847 (10.08%) | 0 → 0 |
| biz_107 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_108 | 0/31,501 (0.00%) → 0/31,501 (0.00%) | 3,097/31,501 (9.83%) → 3,097/31,501 (9.83%) | 0 → 0 |
| biz_109 | 0/33,065 (0.00%) → 0/33,065 (0.00%) | 3,334/33,065 (10.08%) → 3,334/33,065 (10.08%) | 0 → 0 |
| biz_110 | N/A → 0/28,888 (0.00%) | N/A → 2,898/28,888 (10.03%) | 0 → 0 |
| biz_111 | N/A → N/A | 6,518/66,469 (9.81%) → 6,518/66,469 (9.81%) | 0 → 0 |
| biz_112 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_113 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_114 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_115 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_116 | N/A → 0/7,287 (0.00%) | N/A → N/A | 0 → 0 |
| biz_117 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_118 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_119 | 0/34,047 (0.00%) → 0/34,047 (0.00%) | 3,458/34,047 (10.16%) → 3,458/34,047 (10.16%) | 0 → 0 |
| biz_120 | 0/48,389 (0.00%) → 0/48,389 (0.00%) | N/A → N/A | 0 → 0 |
| biz_121 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_122 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_123 | 0/33,630 (0.00%) → 0/33,630 (0.00%) | 0/33,630 (0.00%) → 0/33,630 (0.00%) | 0 → 0 |
| biz_124 | 0/51,044 (0.00%) → 0/51,044 (0.00%) | 5,105/51,044 (10.00%) → 5,105/51,044 (10.00%) | 0 → 0 |
| biz_125 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_126 | N/A → N/A | N/A → N/A | 0 → 0 |
| biz_127 | N/A → N/A | 23,682/33,874 (69.91%) → 23,682/33,874 (69.91%) | 0 → 0 |
| biz_128 | 0/26,505 (0.00%) → 0/26,505 (0.00%) | 2,625/26,505 (9.90%) → 2,625/26,505 (9.90%) | 1454 → 1454 |
| biz_129 | N/A → N/A | 26,912/38,499 (69.90%) → 26,912/38,499 (69.90%) | 0 → 0 |
| biz_130 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_001 | N/A → N/A | 21,652/35,564 (60.88%) → 0/35,564 (0.00%) | 0 → 0 |
| dev_002 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_003 | 0/62,839 (0.00%) → 0/62,839 (0.00%) | 0/62,839 (0.00%) → 0/62,839 (0.00%) | 0 → 0 |
| dev_004 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_005 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_006 | 0/37,833 (0.00%) → 0/37,833 (0.00%) | 0/37,833 (0.00%) → 0/37,833 (0.00%) | 0 → 0 |
| dev_007 | 596/32,022 (1.86%) → 0/32,022 (0.00%) | N/A → N/A | 0 → 0 |
| dev_008 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_009 | N/A → 0/22,490 (0.00%) | N/A → 13,705/22,490 (60.94%) | 0 → 0 |
| dev_010 | N/A → N/A | 0/25,191 (0.00%) → 0/25,191 (0.00%) | 0 → 0 |
| dev_011 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_012 | N/A → N/A | N/A → 0/6,060 (0.00%) | 0 → 0 |
| dev_013 | N/A → N/A | N/A → N/A | 0 → 0 |
| dev_014 | N/A → N/A | N/A → N/A | 0 → 0 |

Final annotation rebuilds are selected by measured missing amounts, with the same raw-row ceiling. Every stored sample for a rebuilt shop is invalidated and replayed; unaffected execution records retain unchanged engine/canonical inputs. Earlier executions are preserved as `exec_before_annotations.jsonl`.

| Shop | Missing line amounts before → after | Final annotation exclusions |
|---|---:|---:|
| biz_105 | 23 → 0 | 23 |
| biz_116 | 32602 → 32602 | 0 |
| biz_117 | 23 → 0 | 23 |
| dev_004 | 27 → 0 | 27 |
| dev_013 | 21 → 0 | 21 |

The first-pass footer audit below treats totals as positional daily candidates using the preceding sale day/source. It exposed a scope defect in the audit itself: monthly footers were compared with a single day. These counts are retained as diagnostic evidence, not asserted equivalent totals. The subsequent raw-label pass below distinguishes daily, monthly and whole-source totals; references without explicit recoverable scope remain unverified. Canon aggregates include all statuses; no best-fitting sign/status policy is chosen.

| Shop | References | Embedded before | Embedded after |
|---|---:|---:|---:|
| dev_003 | 0 | 0/0 | 0/0 |
| dev_005 | 0 | 0/0 | 0/0 |
| dev_001 | 1108 | 1108/1108 | 0/1108 |
| dev_008 | 587 | 587/587 | 20/587 |
| dev_010 | 511 | 17/511 | 17/511 |
| dev_007 | 616 | 616/616 | 20/616 |
| dev_002 | 526 | 17/526 | 17/526 |
| dev_004 | 18 | 18/18 | 18/18 |
| dev_011 | 0 | 0/0 | 0/0 |
| dev_009 | 1080 | 0/1080 | 0/1080 |
| dev_014 | 0 | 0/0 | 0/0 |
| dev_013 | 0 | 0/0 | 0/0 |
| dev_012 | 0 | 0/0 | 0/0 |
| biz_101 | 0 | 0/0 | 0/0 |
| biz_102 | 0 | 0/0 | 0/0 |
| biz_103 | 0 | 0/0 | 0/0 |
| biz_104 | 443 | 443/443 | 15/443 |
| biz_105 | 0 | 0/0 | 0/0 |
| biz_106 | 0 | 0/0 | 0/0 |
| biz_107 | 526 | 0/0 | 0/0 |
| biz_108 | 0 | 0/0 | 0/0 |
| biz_109 | 0 | 0/0 | 0/0 |
| biz_110 | 858 | 0/858 | 0/858 |
| biz_111 | 0 | 0/0 | 0/0 |
| biz_112 | 0 | 0/0 | 0/0 |
| biz_113 | 0 | 0/0 | 0/0 |
| biz_114 | 0 | 0/0 | 0/0 |
| biz_115 | 0 | 0/0 | 0/0 |
| biz_116 | 0 | 0/0 | 0/0 |
| biz_117 | 17 | 17/17 | 17/17 |
| biz_118 | 0 | 0/0 | 0/0 |
| biz_119 | 0 | 0/0 | 0/0 |
| biz_120 | 0 | 0/0 | 0/0 |
| biz_121 | 0 | 0/0 | 0/0 |
| biz_122 | 0 | 0/0 | 0/0 |
| biz_123 | 0 | 0/0 | 0/0 |
| biz_125 | 0 | 0/0 | 0/0 |
| biz_126 | 0 | 0/0 | 0/0 |
| biz_127 | 0 | 0/0 | 0/0 |
| biz_128 | 0 | 0/0 | 0/0 |
| biz_129 | 0 | 0/0 | 0/0 |
| biz_130 | 594 | 594/594 | 20/594 |

Definitive scoped checks use explicit raw footer labels to determine day/month/source scope, selecting each source’s recorded order identities. Overlapping exports can share deduplicated orders; the first header source is not treated as exclusive membership. For this table, before is reconstructed with the builder from HEAD `354e978` on identical raw inputs/profiles; after uses persisted TASK 12 canon. This code baseline differs from the original persisted snapshots in the preceding tables, some of which had not been rebuilt with TASK 11. Source hash/provenance is in `scoped_baseline.json`. Sums use available canonical amounts; missing amount coverage is separately reported and an agreement does not prove completeness. An order spanning a physical file boundary remains a potential partial-source limitation.

| Shop | Scoped before → after | Day after | Month after | Unverified after |
|---|---:|---:|---:|---:|
| dev_001 | 1108/1108 → 0/1108 | 0/1108 | 0/0 | 0 |
| dev_008 | 587/587 → 2/587 | 1/568 | 1/19 | 0 |
| dev_010 | 0/511 → 0/511 | 0/494 | 0/17 | 0 |
| dev_007 | 0/616 → 0/616 | 0/596 | 0/20 | 0 |
| dev_002 | 0/526 → 0/526 | 0/509 | 0/17 | 0 |
| dev_004 | 18/18 → 14/18 | 0/0 | 0/0 | 0 |
| dev_009 | 0/1080 → 0/1080 | 0/1080 | 0/0 | 0 |
| biz_104 | 0/443 → 0/443 | 0/428 | 0/15 | 0 |
| biz_107 | 0/526 → 0/526 | 0/509 | 0/17 | 0 |
| biz_110 | 0/858 → 0/858 | 0/858 | 0/0 | 0 |
| biz_117 | 17/17 → 10/17 | 0/0 | 10/17 | 0 |
| biz_130 | 2/594 → 2/594 | 1/575 | 1/19 | 0 |

Calendar-footer candidates across all partitions of the same profile-declared logical export are shown separately. A physical file may stop mid-day/month; the next file can carry a footer including the preceding partition. This grouping follows profile table membership, not whichever total matches best, and excludes unrelated logical tables. Source-only totals retain their physical scope. No reconstructed-before calendar figure is asserted for this supplementary pass.

| Shop | Logical-export calendar mismatches / compared | Whole-shop calendar candidate when different |
|---|---:|---|
| dev_001 | 0/1108 | — |
| dev_008 | 2/587 | 0/587; semantic scope not inferred |
| dev_010 | 0/511 | — |
| dev_007 | 0/616 | — |
| dev_002 | 0/526 | — |
| dev_004 | 0/0 | — |
| dev_009 | 0/1080 | — |
| biz_104 | 0/443 | — |
| biz_107 | 0/526 | — |
| biz_110 | 0/858 | — |
| biz_117 | 10/17 | 10/17; semantic scope not inferred |
| biz_130 | 0/594 | — |

Using physical scope for source-only totals and profile-declared logical partitions for calendar totals: **26/6884 mismatches** after rebuilding. Remaining differences are retained as export/profile inconsistencies; no line amount, sign, scale or allocation is changed merely to force agreement.


Summary-sheet payment candidates (after rebuild): fields tagged payment/money have no receipt/refund/net subtype, so all recorded method/sign aggregates are compared and no best-fit meaning is assigned. These checks were added after the baseline capture; no before figure is fabricated. Full candidate comparisons are in `after.json`.

| Shop | Summary field | Method / sign | Mismatches / days |
|---|---|---|---:|
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cash / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cash / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cash / negative | 203/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cod / net | 529/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cod / positive | 529/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | cod / negative | 203/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | ewallet / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | ewallet / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | ewallet / negative | 203/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | transfer / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | transfer / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_hoan_khach | transfer / negative | 203/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cash / net | 203/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cash / positive | 203/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cash / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cod / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cod / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | cod / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | ewallet / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | ewallet / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | ewallet / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | transfer / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | transfer / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_rong_cua_ca | transfer / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cash / net | 0/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cash / positive | 0/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cash / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cod / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cod / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | cod / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | ewallet / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | ewallet / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | ewallet / negative | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | transfer / net | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | transfer / positive | 539/539 |
| dev_003 | shift_reports.x_tien_mat_thu | transfer / negative | 539/539 |

Per-reference mismatch examples, exclusion counts, repairs and build warnings are retained in `rebuild.json`; all-shop fields, rates, incomplete counts, source coverage and unused source manifests are in `before.json` / `after.json`. Unmapped summary sheets or extra-table columns without a documented sales-measure/date mapping are not independently reconcilable; these are coverage limitations, not successful checks.

## Public label-free replay

“Answered” includes evidence-backed unanswerable outputs. Question abstention reason is the most frequent sample failure (lexical tie break); vote policy/ties are separate. Complete sample-level and question-level distributions, overall and per shop, are in `artifacts/task12/public_stats.json`.

| Shop | Answered before → after | Abstain after | Failure reasons after |
|---|---:|---:|---|
| dev_001 | 56 → 58 | 29 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Cần một chiều ngày: 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 7; Kiểu dữ liệu không phù hợp phép so sánh: 3; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 3; Số đo chưa định nghĩa: share_of_total: 1; Thiếu chiều line_amount: 2; Tên thực thể không duy nhất: 1; vote_policy: 6; vote_tie: 1 |
| dev_002 | 31 → 32 | 9 | Không tìm thấy thực thể chắc chắn: 1; Tên thực thể không duy nhất: 3; vote_policy: 4; vote_tie: 1 |
| dev_003 | 85 → 88 | 41 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 2; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Không có tồn gốc tại ngày hỏi: 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 11; Kiểu dữ liệu không phù hợp phép so sánh: 1; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Số đo chưa định nghĩa: amount: 2; vote_policy: 20 |
| dev_004 | 29 → 53 | 43 | Bộ lọc ngày cần ngày ISO: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; Cần một chiều ngày: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 1; Không tìm thấy thực thể chắc chắn: 4; Kiểu dữ liệu không phù hợp phép so sánh: 2; Kết quả không phải một số: 3; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều nhóm: 1; Thiếu chiều product: 1; Thiếu chiều receipt_id: 5; Thiếu chiều unit: 1; Thiếu giờ tạo đơn: 5; Thiếu payments.amount: 3; Tên thực thể không duy nhất: 3; vote_policy: 7; vote_tie: 2 |
| dev_005 | 57 → 57 | 30 | Bộ lọc ngày cần ngày ISO: 2; Không tìm thấy thực thể chắc chắn: 7; Thiếu chiều line_amount: 3; Tên thực thể không duy nhất: 3; ValueError: Membership filter requires scalar values: 1; vote_policy: 13; vote_tie: 1 |
| dev_006 | 59 → 62 | 49 | Cần một chiều ngày: 1; Không tìm thấy thực thể chắc chắn: 5; Kết quả không phải một số: 2; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 2; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 1; Số đo chưa định nghĩa: debt_remaining_at_end: 1; Thiếu bảng tồn kho: 6; Thiếu chiều base_unit: 1; Thiếu chiều nhóm: 1; Thiếu lots.received_date: 6; ValueError: Scalar filter requires one value: 1; vote_policy: 19; vote_tie: 2 |
| dev_007 | 42 → 45 | 15 | Thiếu bảng tồn kho: 2; Thiếu giờ tạo đơn: 5; vote_policy: 8 |
| dev_008 | 55 → 58 | 41 | JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 6; Kiểu dữ liệu không phù hợp phép so sánh: 4; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu bảng tồn kho: 3; Thiếu chiều line_amount: 3; Thiếu giờ tạo đơn: 3; vote_policy: 16; vote_tie: 1 |
| dev_009 | 21 → 21 | 0 | none |
| dev_010 | 49 → 49 | 10 | vote_policy: 10 |
| dev_011 | 25 → 25 | 15 | Không tìm thấy thực thể chắc chắn: 4; Tên thực thể không duy nhất: 4; vote_policy: 7 |
| dev_012 | 1 → 16 | 34 | Cần tên bảng other_*: 2; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 1; KeyError: 'table': 2; Không tìm thấy thực thể chắc chắn: 12; LLM unanswerable chưa được kiểm chứng: 7; Thiếu chiều staff_id: 3; Tên thực thể không duy nhất: 3; vote_policy: 4 |
| dev_013 | 12 → 32 | 25 | Bộ lọc ngày cần ngày ISO: 1; Cần tên bảng other_*: 2; Không tìm thấy thực thể chắc chắn: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều line_amount: 3; Thiếu chiều registered_date: 2; Tên thực thể không duy nhất: 2; vote_policy: 12; vote_tie: 1 |
| dev_014 | 15 → 30 | 33 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 1; Không tìm thấy thực thể chắc chắn: 9; LLM unanswerable chưa được kiểm chứng: 4; Thiếu chiều line_amount: 1; Tên thực thể không duy nhất: 3; vote_policy: 12; vote_tie: 1 |

Overall questions answered: **537 → 626 / 1,000**; after abstentions: **374**. These are coverage statistics, not public accuracy.

Overall question abstention reasons: Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 2; Bộ lọc ngày cần ngày ISO: 4; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 5; Cần một chiều ngày: 3; Cần tên bảng other_*: 4; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 1; JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 1; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 1; KeyError: 'table': 2; Không có tồn gốc tại ngày hỏi: 1; Không có đối tượng phù hợp: 3; Không tìm thấy thực thể chắc chắn: 67; Kiểu dữ liệu không phù hợp phép so sánh: 10; Kết quả không phải một số: 8; LLM unanswerable chưa được kiểm chứng: 17; Mẫu số bằng 0: 5; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 1; Số đo chưa định nghĩa: amount: 2; Số đo chưa định nghĩa: debt_remaining_at_end: 1; Số đo chưa định nghĩa: share_of_total: 1; Thiếu bảng tồn kho: 11; Thiếu chiều base_unit: 1; Thiếu chiều line_amount: 12; Thiếu chiều nhóm: 2; Thiếu chiều product: 1; Thiếu chiều receipt_id: 5; Thiếu chiều registered_date: 2; Thiếu chiều staff_id: 3; Thiếu chiều unit: 1; Thiếu giờ tạo đơn: 13; Thiếu lots.received_date: 6; Thiếu payments.amount: 3; Tên thực thể không duy nhất: 22; ValueError: Membership filter requires scalar values: 1; ValueError: Scalar filter requires one value: 1; vote_policy: 138; vote_tie: 10.

| Shop | Samples answered | Samples abstain | Sample failure reasons |
|---|---:|---:|---|
| dev_001 | 312 | 123 | Bộ lọc ngày cần ngày ISO: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 8; Cần một chiều ngày: 5; JSONDecodeError: Unterminated string starting at: line 1 column 3719 (char 3718): 1; JSONDecodeError: Unterminated string starting at: line 117 column 16 (char 2397): 1; Không có đối tượng phù hợp: 4; Không tìm thấy thực thể chắc chắn: 38; Kiểu dữ liệu không phù hợp phép so sánh: 14; Kết quả không phải một số: 8; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 18; Số đo chưa định nghĩa: share_of_total: 5; Thiếu chiều line_amount: 9; Tên thực thể không duy nhất: 5; ValueError: Scalar filter requires one value: 1 |
| dev_002 | 180 | 25 | Không tìm thấy thực thể chắc chắn: 8; Số đo chưa định nghĩa: share_of_total: 1; Tên thực thể không duy nhất: 15; ValueError: Scalar filter requires one value: 1 |
| dev_003 | 513 | 132 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 10; Bộ lọc ngày cần ngày ISO: 1; Bộ lọc số không hợp lệ: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 5; Cần một chiều ngày: 3; JSONDecodeError: Unterminated string starting at: line 1 column 3328 (char 3327): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3836 (char 3835): 1; Không có tồn gốc tại ngày hỏi: 6; Không có đối tượng phù hợp: 5; Không tìm thấy thực thể chắc chắn: 63; Kiểu dữ liệu không phù hợp phép so sánh: 6; Kết quả không phải một số: 5; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 1; Số đo chưa định nghĩa: amount: 10; Số đo chưa định nghĩa: debt_outstanding: 1; Thiếu chiều nhóm: 2; Tên thực thể không duy nhất: 1; ValueError: Comparison filter requires a scalar: 1; ValueError: Membership filter requires scalar values: 1; ValueError: Scalar filter requires one value: 3 |
| dev_004 | 297 | 183 | Bộ lọc ngày cần ngày ISO: 5; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 10; Cần một chiều ngày: 5; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 2; JSONDecodeError: Unterminated string starting at: line 1 column 2198 (char 2197): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3741 (char 3740): 1; JSONDecodeError: Unterminated string starting at: line 148 column 18 (char 2536): 1; JSONDecodeError: Unterminated string starting at: line 149 column 16 (char 2440): 1; JSONDecodeError: Unterminated string starting at: line 173 column 3 (char 2602): 1; JSONDecodeError: Unterminated string starting at: line 174 column 5 (char 2755): 1; Không tìm thấy thực thể chắc chắn: 24; Kiểu dữ liệu không phù hợp phép so sánh: 11; Kết quả không phải danh sách: 1; Kết quả không phải một số: 16; LLM unanswerable chưa được kiểm chứng: 3; Thiếu chiều delivery_date: 2; Thiếu chiều nhóm: 5; Thiếu chiều product: 5; Thiếu chiều receipt_id: 25; Thiếu chiều unit: 5; Thiếu giờ tạo đơn: 25; Thiếu payments.amount: 15; Tên thực thể không duy nhất: 15; ValueError: Membership filter requires scalar values: 2; ValueError: Scalar filter requires one value: 1 |
| dev_005 | 337 | 98 | Bộ lọc ngày cần ngày ISO: 10; Cần một chiều ngày: 1; JSONDecodeError: Unterminated string starting at: line 1 column 3814 (char 3813): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3893 (char 3892): 1; JSONDecodeError: Unterminated string starting at: line 1 column 4130 (char 4129): 1; Không tìm thấy thực thể chắc chắn: 37; Kiểu dữ liệu không phù hợp phép so sánh: 1; Kết quả không phải một số: 4; Mẫu số bằng 0: 7; Thiếu chiều line_amount: 15; Tên thực thể không duy nhất: 15; ValueError: Membership filter requires scalar values: 5 |
| dev_006 | 385 | 170 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 4; Cần một chiều ngày: 6; JSONDecodeError: Expecting property name enclosed in double quotes: line 122 column 14 (char 2444): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3179 (char 3178): 1; Không tìm thấy thực thể chắc chắn: 30; Kết quả không phải một số: 13; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 10; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 7; Số đo chưa định nghĩa: debt_outstanding: 1; Số đo chưa định nghĩa: debt_remaining_at_end: 6; Thiếu bảng tồn kho: 34; Thiếu chiều base_unit: 5; Thiếu chiều nhóm: 5; Thiếu lots.received_date: 26; ValueError: Membership filter requires scalar values: 4; ValueError: Scalar filter requires one value: 12 |
| dev_007 | 254 | 46 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; Không tìm thấy thực thể chắc chắn: 6; Thiếu bảng tồn kho: 10; Thiếu chiều unit: 3; Thiếu giờ tạo đơn: 25 |
| dev_008 | 336 | 159 | Bộ lọc ngày cần ngày ISO: 4; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 163 column 18 (char 3064): 1; JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3199): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3205): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2533 (char 2532): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3350 (char 3349): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3372 (char 3371): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3602 (char 3601): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3862 (char 3861): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3944 (char 3943): 1; JSONDecodeError: Unterminated string starting at: line 164 column 16 (char 3339): 1; JSONDecodeError: Unterminated string starting at: line 165 column 17 (char 3160): 1; JSONDecodeError: Unterminated string starting at: line 173 column 14 (char 3257): 1; JSONDecodeError: Unterminated string starting at: line 21 column 2965 (char 3342): 1; JSONDecodeError: Unterminated string starting at: line 267 column 5 (char 3011): 1; JSONDecodeError: Unterminated string starting at: line 91 column 41 (char 2720): 1; Không có một giá duy nhất trong kỳ: 1; Không có đối tượng phù hợp: 6; Không tìm thấy thực thể chắc chắn: 36; Kiểu dữ liệu không phù hợp phép so sánh: 20; Kết quả không phải một số: 7; LLM unanswerable chưa được kiểm chứng: 9; Thiếu bảng tồn kho: 17; Thiếu chiều line_amount: 18; Thiếu chiều nhóm: 1; Thiếu chiều qty: 2; Thiếu giờ tạo đơn: 15; Tên thực thể không duy nhất: 1; ValueError: Membership filter requires scalar values: 3 |
| dev_009 | 105 | 0 | none |
| dev_010 | 284 | 11 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 3; Mẫu số bằng 0: 4; Số đo chưa định nghĩa: debt_remaining_at_end: 3; ValueError: Scalar filter requires one value: 1 |
| dev_011 | 140 | 60 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; JSONDecodeError: Unterminated string starting at: line 1 column 3829 (char 3828): 1; Không tìm thấy thực thể chắc chắn: 25; Tên thực thể không duy nhất: 29; ValueError: Scalar filter requires one value: 3 |
| dev_012 | 93 | 157 | Cần tên bảng other_*: 7; JSONDecodeError: Unterminated string starting at: line 119 column 5 (char 2279): 1; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 2; JSONDecodeError: Unterminated string starting at: line 192 column 5 (char 2729): 1; KeyError: 'table': 11; Không tìm thấy thực thể chắc chắn: 58; LLM unanswerable chưa được kiểm chứng: 32; Mẫu số bằng 0: 5; Thiếu chiều is_non_goods: 2; Thiếu chiều nhóm: 2; Thiếu chiều staff_id: 13; Thiếu khả năng chưa chứng minh thiếu nguồn: deliveries.delivery_date: 4; Tên thực thể không duy nhất: 14; ValueError: Membership filter requires scalar values: 4; ValueError: Scalar filter requires one value: 1 |
| dev_013 | 212 | 73 | Bộ lọc ngày cần ngày ISO: 6; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 4; Cần tên bảng other_*: 9; KeyError: 'table': 1; Không tìm thấy thực thể chắc chắn: 6; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 1; Thiếu chiều line_amount: 15; Thiếu chiều registered_date: 9; Tên thực thể không duy nhất: 16; ValueError: Scalar filter requires one value: 1 |
| dev_014 | 189 | 126 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 7; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 18 (char 2378): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 20 (char 2560): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 124 column 24 (char 2094): 1; JSONDecodeError: Expecting value: line 217 column 10 (char 2685): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3054 (char 3053): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 2; JSONDecodeError: Unterminated string starting at: line 1 column 3469 (char 3468): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3505 (char 3504): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3558 (char 3557): 1; JSONDecodeError: Unterminated string starting at: line 118 column 12 (char 2277): 2; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2439): 1; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2455): 1; JSONDecodeError: Unterminated string starting at: line 205 column 7 (char 2629): 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 49; LLM unanswerable chưa được kiểm chứng: 22; Số đo chưa định nghĩa: debt_amount: 1; Thiếu chiều line_amount: 5; Tên thực thể không duy nhất: 16; ValueError: Membership filter requires scalar values: 1; ValueError: Scalar filter requires one value: 5 |

Overall samples answered: 3637/5,000; abstain: 1363. Failure reasons: Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 11; Bộ lọc ngày cần ngày ISO: 27; Bộ lọc số không hợp lệ: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 47; Cần một chiều ngày: 20; Cần tên bảng other_*: 16; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 18 (char 2378): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 20 (char 2560): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 122 column 14 (char 2444): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 124 column 24 (char 2094): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 163 column 18 (char 3064): 1; JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3199): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3205): 1; JSONDecodeError: Expecting value: line 217 column 10 (char 2685): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2198 (char 2197): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2533 (char 2532): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3054 (char 3053): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3179 (char 3178): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3328 (char 3327): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3350 (char 3349): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3372 (char 3371): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 2; JSONDecodeError: Unterminated string starting at: line 1 column 3469 (char 3468): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3505 (char 3504): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3558 (char 3557): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3602 (char 3601): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3719 (char 3718): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3741 (char 3740): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3814 (char 3813): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3829 (char 3828): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3836 (char 3835): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3862 (char 3861): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3893 (char 3892): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3944 (char 3943): 1; JSONDecodeError: Unterminated string starting at: line 1 column 4130 (char 4129): 1; JSONDecodeError: Unterminated string starting at: line 117 column 16 (char 2397): 1; JSONDecodeError: Unterminated string starting at: line 118 column 12 (char 2277): 2; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2439): 1; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2455): 1; JSONDecodeError: Unterminated string starting at: line 119 column 5 (char 2279): 1; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 2; JSONDecodeError: Unterminated string starting at: line 148 column 18 (char 2536): 1; JSONDecodeError: Unterminated string starting at: line 149 column 16 (char 2440): 1; JSONDecodeError: Unterminated string starting at: line 164 column 16 (char 3339): 1; JSONDecodeError: Unterminated string starting at: line 165 column 17 (char 3160): 1; JSONDecodeError: Unterminated string starting at: line 173 column 14 (char 3257): 1; JSONDecodeError: Unterminated string starting at: line 173 column 3 (char 2602): 1; JSONDecodeError: Unterminated string starting at: line 174 column 5 (char 2755): 1; JSONDecodeError: Unterminated string starting at: line 192 column 5 (char 2729): 1; JSONDecodeError: Unterminated string starting at: line 205 column 7 (char 2629): 1; JSONDecodeError: Unterminated string starting at: line 21 column 2965 (char 3342): 1; JSONDecodeError: Unterminated string starting at: line 267 column 5 (char 3011): 1; JSONDecodeError: Unterminated string starting at: line 91 column 41 (char 2720): 1; KeyError: 'table': 12; Không có một giá duy nhất trong kỳ: 1; Không có tồn gốc tại ngày hỏi: 6; Không có đối tượng phù hợp: 16; Không tìm thấy thực thể chắc chắn: 380; Kiểu dữ liệu không phù hợp phép so sánh: 52; Kết quả không phải danh sách: 1; Kết quả không phải một số: 53; LLM unanswerable chưa được kiểm chứng: 86; Mẫu số bằng 0: 46; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 7; Số đo chưa định nghĩa: amount: 10; Số đo chưa định nghĩa: debt_amount: 1; Số đo chưa định nghĩa: debt_outstanding: 2; Số đo chưa định nghĩa: debt_remaining_at_end: 9; Số đo chưa định nghĩa: share_of_total: 6; Thiếu bảng tồn kho: 61; Thiếu chiều base_unit: 5; Thiếu chiều delivery_date: 2; Thiếu chiều is_non_goods: 2; Thiếu chiều line_amount: 62; Thiếu chiều nhóm: 15; Thiếu chiều product: 5; Thiếu chiều qty: 2; Thiếu chiều receipt_id: 25; Thiếu chiều registered_date: 9; Thiếu chiều staff_id: 13; Thiếu chiều unit: 8; Thiếu giờ tạo đơn: 65; Thiếu khả năng chưa chứng minh thiếu nguồn: deliveries.delivery_date: 4; Thiếu lots.received_date: 26; Thiếu payments.amount: 15; Tên thực thể không duy nhất: 127; ValueError: Comparison filter requires a scalar: 1; ValueError: Membership filter requires scalar values: 20; ValueError: Scalar filter requires one value: 29.

## Entity failure analysis

Input-only mention counts from both original train and public traces are saved in `*_entity_failures.json`. Frequent failures include descriptions of customer-frequency groups generated as person names, short product families with multiple catalog variants, and absent catalog identities. Existing token normalization already handles accent/case/spacing and numeric packaging abbreviations. No region-specific synonyms or shop-specific aliases were added, and no ambiguous size/strength variant is selected by lowering confidence.

## GPU re-profile and cloud rebuild

The pre-build audit lists unmapped date/time-, money- and ID-like columns, plus mapped date cells carrying explicit clocks. These are conservative Stage B/C review candidates, not proof that every candidate is the missing semantic field. Full source columns, mapped fields and example values appear in `before.json`.

GPU profile-review candidates: `biz_106`, `biz_108`, `biz_109`, `biz_111`, `biz_112`, `biz_116`, `biz_118`, `biz_119`, `biz_120`, `biz_121`, `biz_122`, `biz_123`, `biz_124`, `biz_127`, `biz_128`, `biz_129`, `dev_001`, `dev_003`, `dev_004`, `dev_005`, `dev_006`, `dev_007`, `dev_008`, `dev_009`, `dev_010`, `dev_014`.

Additional profile review from build warnings: `biz_105`, `biz_117`, `biz_130`, `dev_002`, `dev_011`, `dev_013`. Warnings include non-sales fill-down rules requiring an unavailable order_id, invalid/conflicting unit conversions, and missing separate-return tables. These source/profile limitations remain explicit; no unsupported relationship or conversion is guessed.

Additional staff-identity linkage review: `dev_012`. These profiles record transaction staff_name and a separate staff catalogue, while canonical staff_id is missing. No identity join or full-name alias is invented from that incomplete mapping.

| Shop | Build warnings by kind |
|---|---|
| dev_003 | skipped_table: 2; unit_conversion: 2 |
| dev_005 | return_rules: 1; skipped_table: 1; unit_conversion: 30 |
| dev_008 | skipped_table: 1 |
| dev_007 | skipped_table: 1 |
| dev_002 | skipped_table: 1; unit_conversion: 1 |
| dev_011 | skipped_table: 1 |
| dev_014 | skipped_table: 2 |
| dev_013 | skipped_table: 1 |
| biz_105 | skipped_table: 2; unit_conversion: 1 |
| biz_106 | skipped_table: 1 |
| biz_108 | skipped_table: 2 |
| biz_109 | skipped_table: 1 |
| biz_116 | skipped_table: 1 |
| biz_117 | return_rules: 1; skipped_table: 1 |
| biz_119 | return_rules: 2; skipped_table: 5 |
| biz_120 | return_rules: 2; skipped_table: 2 |
| biz_121 | return_rules: 1; skipped_table: 2; unit_conversion: 30 |
| biz_122 | return_rules: 2; unit_conversion: 30 |
| biz_123 | return_rules: 3; skipped_table: 3 |
| biz_127 | skipped_table: 1 |
| biz_128 | skipped_table: 1 |
| biz_130 | skipped_table: 1 |

Cloud rebuild required (not built locally): `dev_006` (302,800 raw rows), `biz_124` (305,973 raw rows).

## Verification and artifacts

Full suite: **189 tests passed** using `.venv/bin/python -m unittest discover -s tests`; log in `artifacts/task12/tests.log`. Regression tests cover precedence, multi-line abstention, raw subtotal/annotation preservation and exclusion, timestamp derivation, shared detail/header aggregation, signed returns, strict malformed plans, nested period repairs, typed filters, category ambiguity, incomplete-sum exclusion, footer scope, overlapping export membership, logical export partitions and summary candidate comparisons. `git diff --check` passed.

Replay copies: `artifacts/runs/public_r1_t12`, `artifacts/runs/train_r2_t12`. Reproduction: audit before → sequential rebuild → audit after → exec/vote copied specs → train calibration → apply train thresholds to public → report. Audit scripts never load labels. Train evaluation/calibration are the only label-aware steps.

The repository `.git` is read-only. Commit and verified bundle are produced with a writable temporary Git directory; see `artifacts/task12/commit.txt` and `artifacts/task12/task12-label-free-gap.bundle`. An unrelated working-tree change in `scripts/cloud_bootstrap.py` is excluded from this commit. No push.
