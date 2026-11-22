# TASK 11 results

Input-only diagnostics. No public gold or public evaluation files were read. Train labels are used only by final calibration/evaluation.

## Root causes

- `dev_002`: one repeated column-header identity (`Mã đơn hàng`) and attached footer contaminated the sales union. 53,164 real orders were already dated.
- `dev_010`: 382 daily totals in the order-header table had no transaction dates; 25,191 real orders were dated. Lines join by `order_id`; no alternate join key was needed.
- `dev_012`: 18 repair-book annotations (`Ghi chú: ...`) in the date column became empty orders after parsing. All 6,060 actual repair tickets were dated.
- `biz_107`: 526 daily totals became synthetic orders. Existing runtime filtering masked these; the builder now removes them too.
- `require(orders, order_date)` rejects any missing date, so a few export rows caused whole-shop abstention. Genuine undated transactions remain strict failures.

Generic builder filtering runs before fill-down: repeated headers need at least two raw cells matching their column names; subtotal labels require no product code/quantity/unit price; single-cell annotations must occur in a mapped order-date column. Existing line-to-order field propagation is retained. Missing or null dates now fall back to recorded sale extensions or `order_ts.date`; conflicting dates are not guessed. The engine’s existing unique-date recovery from lines/timestamps is covered by new regression tests.

## All-shop date coverage

Coverage is non-null canonical `order_date`, before runtime recovery. Row counts decrease only when export furniture is excluded.

| Shop | Orders before → after | Dated before | Dated after | Coverage before → after |
|---|---:|---:|---:|---:|
| biz_101 | 22,428 → 22,428 | 22,428 | 22,428 | 100.000% → 100.000% |
| biz_102 | 34,165 → 34,165 | 34,165 | 34,165 | 100.000% → 100.000% |
| biz_103 | 18,133 → 18,133 | 18,133 | 18,133 | 100.000% → 100.000% |
| biz_104 | 39,006 → 39,006 | 39,006 | 39,006 | 100.000% → 100.000% |
| biz_105 | 86,142 → 86,142 | 86,142 | 86,142 | 100.000% → 100.000% |
| biz_106 | 78,847 → 78,847 | 78,847 | 78,847 | 100.000% → 100.000% |
| biz_107 | 43,605 → 43,079 | 43,079 | 43,079 | 98.794% → 100.000% |
| biz_108 | 31,501 → 31,501 | 31,501 | 31,501 | 100.000% → 100.000% |
| biz_109 | 33,065 → 33,065 | 33,065 | 33,065 | 100.000% → 100.000% |
| biz_110 | 28,888 → 28,888 | 28,888 | 28,888 | 100.000% → 100.000% |
| biz_111 | 66,469 → 66,469 | 66,469 | 66,469 | 100.000% → 100.000% |
| biz_112 | 70,778 → 70,778 | 70,778 | 70,778 | 100.000% → 100.000% |
| biz_113 | 32,994 → 32,994 | 32,994 | 32,994 | 100.000% → 100.000% |
| biz_114 | 11,875 → 11,875 | 11,875 | 11,875 | 100.000% → 100.000% |
| biz_115 | 13,009 → 13,009 | 13,009 | 13,009 | 100.000% → 100.000% |
| biz_116 | 18,099 → 18,099 | 18,099 | 18,099 | 100.000% → 100.000% |
| biz_117 | 14,992 → 14,992 | 14,992 | 14,992 | 100.000% → 100.000% |
| biz_118 | 20,869 → 20,869 | 20,869 | 20,869 | 100.000% → 100.000% |
| biz_119 | 34,047 → 34,047 | 34,047 | 34,047 | 100.000% → 100.000% |
| biz_120 | 48,389 → 48,389 | 48,389 | 48,389 | 100.000% → 100.000% |
| biz_121 | 44,042 → 44,042 | 44,042 | 44,042 | 100.000% → 100.000% |
| biz_122 | 55,079 → 55,079 | 55,079 | 55,079 | 100.000% → 100.000% |
| biz_123 | 33,630 → 33,630 | 33,630 | 33,630 | 100.000% → 100.000% |
| biz_124 | 51,044 → 51,044 | 51,044 | 51,044 | 100.000% → 100.000% |
| biz_125 | 20,977 → 20,977 | 20,977 | 20,977 | 100.000% → 100.000% |
| biz_126 | 66,429 → 66,429 | 66,429 | 66,429 | 100.000% → 100.000% |
| biz_127 | 33,874 → 33,874 | 33,874 | 33,874 | 100.000% → 100.000% |
| biz_128 | 26,505 → 26,505 | 26,505 | 26,505 | 100.000% → 100.000% |
| biz_129 | 38,499 → 38,499 | 38,499 | 38,499 | 100.000% → 100.000% |
| biz_130 | 45,878 → 45,878 | 45,878 | 45,878 | 100.000% → 100.000% |
| dev_001 | 35,564 → 35,564 | 35,564 | 35,564 | 100.000% → 100.000% |
| dev_002 | 53,165 → 53,164 | 53,164 | 53,164 | 99.998% → 100.000% |
| dev_003 | 62,839 → 62,839 | 62,839 | 62,839 | 100.000% → 100.000% |
| dev_004 | 14,681 → 14,681 | 14,681 | 14,681 | 100.000% → 100.000% |
| dev_005 | 40,330 → 40,330 | 40,330 | 40,330 | 100.000% → 100.000% |
| dev_006 | 37,833 → 37,833 | 37,833 | 37,833 | 100.000% → 100.000% |
| dev_007 | 32,022 → 32,022 | 32,022 | 32,022 | 100.000% → 100.000% |
| dev_008 | 40,154 → 40,154 | 40,154 | 40,154 | 100.000% → 100.000% |
| dev_009 | 22,490 → 22,490 | 22,490 | 22,490 | 100.000% → 100.000% |
| dev_010 | 25,573 → 25,191 | 25,191 | 25,191 | 98.506% → 100.000% |
| dev_011 | 3,819 → 3,819 | 3,819 | 3,819 | 100.000% → 100.000% |
| dev_012 | 6,078 → 6,060 | 6,060 | 6,060 | 99.704% → 100.000% |
| dev_013 | 11,834 → 11,834 | 11,834 | 11,834 | 100.000% → 100.000% |
| dev_014 | 6,334 → 6,334 | 6,334 | 6,334 | 100.000% → 100.000% |

Rebuilt sequentially: `biz_107`, `dev_002`, `dev_010`, `dev_012`. No other shop was rebuilt. All 44 canonical shops now have 100% date coverage. Across source tables, exclusions were: biz_107 526 subtotals; dev_002 420 repeated headers + 526 subtotals; dev_010 226 repeated headers + 511 subtotals; dev_012 18 annotations. Many repeated export rows were previously attached to real order IDs, so excluded source-row counts exceed the change in order counts.

Inventories above the local ceiling: `biz_124` = 305,973 rows; `dev_006` = 302,800 rows. Reported for cloud rebuilding; left unchanged locally (their date coverage is already complete).

Build warning retained for review: `dev_002` has a unit-conversion table profile requesting fill-down without an order ID; the builder reports that table as skipped and its conversion table as missing. This is separate from the repaired sales/date path.

## Generic resolver changes

Repeated tokenization/scoring uses bounded caches. Unique exact normalized names precede containment/fuzzy matches. Accent/case/spacing-insensitive matching is retained and extended with token-set similarity, whole-token containment, reordered tokens, unit/number splitting (`500mg` / `500 mg`) and packaging initialisms (`H10V` / `hộp 10 vỉ`). Conflicting numbers limit confidence. Exact actual product codes precede category/name matches; exact categories precede fuzzy product matches. Candidate ties sort by code. Distinct actual codes sharing the same normalized name remain ambiguous without a supplied code. Name-only catalogs merge normalized spelling variants and map their sale lines to the same identity, so totals include every spelling.

Inspection inputs with mention text and top five canon candidates are saved in `artifacts/task11/entity_inputs.json`. Examples:

- `dev_002`: `Nước ép cam (M)` and `Latte (M)` each matched several case/space/accent variants without actual product codes; these now share an identity. Category mentions such as `trà` have no recorded category on this name-only shop, so no category is invented.
- `dev_008`: `Đậu phụ rán giòn` → `Đậu hũ chiên giòn`, `cháo ngao` → `Cháo nghêu`, and `cá tràu` → `cá lóc` require semantic/regional synonym knowledge beyond normalization. No shop-specific alias or lowered confidence threshold was added.
- `dev_012`: `SH Mode` / `Air Blade` have no product catalog candidates. Full staff names exist in an extra staff table, while tickets record short names; vehicle parsing and staff identity joins require separate semantics. These remain conservative failures. Generic metric/question phrases also occur among model-produced mentions.

## Public label-free replay

The original runs are preserved. Each copied public question has five stored samples. “Answered” includes evidence-backed `unanswerable` outputs. Question-level abstention reasons below use the most frequent sample failure (lexical tie break); policy rejection is reported separately. Table labels use the first error line; full sample failures and before/after distributions are in `artifacts/task11/public_stats.json`.

Public questions answered/abstain: **445/555 → 582/418**. These are coverage counts, not public accuracy.

Targeted sample failures: `dev_008` not-found 46 → 36; `dev_002` duplicate-name 30 → 15; `dev_012` not-found 53 → 53. Missing `orders.order_date` failures are zero after replay (previously dev_002 160, dev_010 294, dev_012 112). Repair-book abstentions now expose the remaining missing line amounts, missing staff/vehicle dimensions and absent catalog identities.

| Shop | Answered before → after | Abstain before → after | After abstentions by reason |
|---|---:|---:|---|
| dev_001 | 54 → 57 | 33 → 30 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Cần một chiều ngày: 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 7; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 3; Số đo chưa định nghĩa: share_of_total: 1; Thiếu chiều line_amount: 2; Thiếu qty_base: 1; TypeError: '>=' not supported between instances of 'str' and 'float': 2; TypeError: Invalid comparison between dtype=str and int: 1; Tên thực thể không duy nhất: 1; ValidationError: 1 validation error for QuerySpec: 1; vote_policy: 5; vote_tie: 1 |
| dev_002 | 0 → 33 | 41 → 8 | Không tìm thấy thực thể chắc chắn: 1; Tên thực thể không duy nhất: 3; vote_policy: 3; vote_tie: 1 |
| dev_003 | 86 → 96 | 43 → 33 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 2; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; Không có tồn gốc tại ngày hỏi: 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 11; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Số đo chưa định nghĩa: amount: 2; TypeError: Invalid comparison between dtype=str and int: 1; ValidationError: 1 validation error for QuerySpec: 1; vote_policy: 11 |
| dev_004 | 25 → 31 | 71 → 65 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; Cần một chiều ngày: 1; Không tìm thấy thực thể chắc chắn: 4; Kết quả không phải một số: 3; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều nhóm: 1; Thiếu chiều product: 1; Thiếu chiều receipt_id: 5; Thiếu chiều unit: 1; Thiếu giờ tạo đơn: 5; Thiếu line_amount: 25; Thiếu payments.amount: 3; TypeError: '>=' not supported between instances of 'Timestamp' and 'str': 1; TypeError: Invalid comparison between dtype=str and int: 2; Tên thực thể không duy nhất: 3; vote_policy: 6; vote_tie: 1 |
| dev_005 | 57 → 62 | 30 → 25 | Không tìm thấy thực thể chắc chắn: 7; Thiếu chiều line_amount: 3; TypeError: '>=' not supported between instances of 'datetime.date' and 'int': 2; Tên thực thể không duy nhất: 3; ValueError: Membership filter requires scalar values: 1; vote_policy: 8; vote_tie: 1 |
| dev_006 | 58 → 67 | 53 → 44 | Cần một chiều ngày: 1; Không tìm thấy thực thể chắc chắn: 4; Kết quả không phải một số: 2; LLM unanswerable chưa được kiểm chứng: 1; Mẫu số bằng 0: 2; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 1; Số đo chưa định nghĩa: debt_remaining_at_end: 1; Thiếu bảng tồn kho: 6; Thiếu chiều base_unit: 1; Thiếu chiều nhóm: 1; Thiếu lots.received_date: 6; ValidationError: 1 validation error for QuerySpec: 4; ValueError: Scalar filter requires one value: 2; vote_policy: 10; vote_tie: 2 |
| dev_007 | 42 → 45 | 18 → 15 | Thiếu bảng tồn kho: 2; Thiếu chiều unit: 1; Thiếu giờ tạo đơn: 5; Thiếu qty_base: 1; ValidationError: 1 validation error for QuerySpec: 3; vote_policy: 3 |
| dev_008 | 51 → 59 | 48 → 40 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 6; Kết quả không phải một số: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu bảng tồn kho: 3; Thiếu chiều line_amount: 3; Thiếu giờ tạo đơn: 3; Thiếu qty_base: 2; TypeError: '>=' not supported between instances of 'str' and 'int': 2; TypeError: Invalid comparison between dtype=str and int: 2; ValidationError: 1 validation error for QuerySpec: 1; ValueError: Membership filter requires scalar values: 1; vote_policy: 10; vote_tie: 1 |
| dev_009 | 21 → 21 | 0 → 0 | none |
| dev_010 | 0 → 55 | 59 → 4 | vote_policy: 4 |
| dev_011 | 26 → 26 | 14 → 14 | Không tìm thấy thực thể chắc chắn: 4; Tên thực thể không duy nhất: 4; vote_policy: 6 |
| dev_012 | 0 → 1 | 50 → 49 | Cần tên bảng other_*: 2; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 1; KeyError: 'table': 1; Không tìm thấy thực thể chắc chắn: 11; LLM unanswerable chưa được kiểm chứng: 7; Mẫu số bằng 0: 1; Thiếu chiều staff_id: 3; Thiếu line_amount: 16; Tên thực thể không duy nhất: 3; ValidationError: 1 validation error for QuerySpec: 2; ValidationError: 2 validation errors for QuerySpec: 1; vote_policy: 1 |
| dev_013 | 12 → 14 | 45 → 43 | Cần tên bảng other_*: 2; Không tìm thấy thực thể chắc chắn: 1; LLM unanswerable chưa được kiểm chứng: 1; Thiếu chiều line_amount: 3; Thiếu chiều registered_date: 3; Thiếu line_amount: 24; Tên thực thể không duy nhất: 2; ValidationError: 1 validation error for QuerySpec: 1; vote_policy: 5; vote_tie: 1 |
| dev_014 | 13 → 15 | 50 → 48 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 20 (char 2560): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 1; JSONDecodeError: Unterminated string starting at: line 118 column 12 (char 2277): 1; Không tìm thấy thực thể chắc chắn: 10; LLM unanswerable chưa được kiểm chứng: 4; Thiếu chiều line_amount: 1; Thiếu line_amount: 15; Tên thực thể không duy nhất: 3; ValidationError: 1 validation error for QuerySpec: 4; vote_policy: 6 |

Sample-level totals:

| Shop | Answered | Abstain | Reasons |
|---|---:|---:|---|
| dev_001 | 302 | 133 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 9; Cần một chiều ngày: 5; JSONDecodeError: Unterminated string starting at: line 1 column 3719 (char 3718): 1; JSONDecodeError: Unterminated string starting at: line 117 column 16 (char 2397): 1; Không có đối tượng phù hợp: 4; Không tìm thấy thực thể chắc chắn: 38; Kết quả không phải một số: 8; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 16; Question timeout (20s): 2; Số đo chưa định nghĩa: share_of_total: 5; Thiếu chiều line_amount: 9; Thiếu qty_base: 5; TypeError: '>=' not supported between instances of 'str' and 'float': 10; TypeError: Invalid comparison between dtype=str and int: 4; Tên thực thể không duy nhất: 5; ValidationError: 1 validation error for QuerySpec: 5; ValueError: Scalar filter requires one value: 1 |
| dev_002 | 178 | 27 | Không tìm thấy thực thể chắc chắn: 8; Số đo chưa định nghĩa: share_of_total: 1; Tên thực thể không duy nhất: 15; ValidationError: 1 validation error for QuerySpec: 2; ValueError: Scalar filter requires one value: 1 |
| dev_003 | 500 | 145 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 10; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 5; Cần một chiều ngày: 3; JSONDecodeError: Unterminated string starting at: line 1 column 3328 (char 3327): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3836 (char 3835): 1; Không có tồn gốc tại ngày hỏi: 6; Không có đối tượng phù hợp: 5; Không tìm thấy thực thể chắc chắn: 63; Kết quả không phải một số: 5; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 1; Số đo chưa định nghĩa: amount: 10; Số đo chưa định nghĩa: debt_outstanding: 1; Thiếu chiều nhóm: 2; TypeError: '<' not supported between instances of 'Timestamp' and 'str': 1; TypeError: '>' not supported between instances of 'float' and 'str': 6; TypeError: Invalid comparison between dtype=str and int: 6; Tên thực thể không duy nhất: 1; ValidationError: 1 validation error for QuerySpec: 8; ValueError: Comparison filter requires a scalar: 1; ValueError: Membership filter requires scalar values: 1; ValueError: Scalar filter requires one value: 3 |
| dev_004 | 175 | 305 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 12; Cần một chiều ngày: 5; JSONDecodeError: Expecting property name enclosed in double quotes: line 137 column 28 (char 2456): 2; JSONDecodeError: Unterminated string starting at: line 1 column 2198 (char 2197): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3741 (char 3740): 1; JSONDecodeError: Unterminated string starting at: line 148 column 18 (char 2536): 1; JSONDecodeError: Unterminated string starting at: line 149 column 16 (char 2440): 1; JSONDecodeError: Unterminated string starting at: line 173 column 3 (char 2602): 1; JSONDecodeError: Unterminated string starting at: line 174 column 5 (char 2755): 1; Không tìm thấy thực thể chắc chắn: 24; Kết quả không phải danh sách: 1; Kết quả không phải một số: 16; LLM unanswerable chưa được kiểm chứng: 3; Thiếu chiều delivery_date: 2; Thiếu chiều nhóm: 5; Thiếu chiều product: 5; Thiếu chiều receipt_id: 25; Thiếu chiều unit: 5; Thiếu giờ tạo đơn: 25; Thiếu line_amount: 123; Thiếu payments.amount: 16; TypeError: '>=' not supported between instances of 'Timestamp' and 'str': 2; TypeError: Invalid comparison between dtype=str and int: 10; Tên thực thể không duy nhất: 15; ValueError: Membership filter requires scalar values: 2; ValueError: Scalar filter requires one value: 1 |
| dev_005 | 333 | 102 | Cần một chiều ngày: 1; JSONDecodeError: Unterminated string starting at: line 1 column 3814 (char 3813): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3893 (char 3892): 1; JSONDecodeError: Unterminated string starting at: line 1 column 4130 (char 4129): 1; Không tìm thấy thực thể chắc chắn: 37; Kết quả không phải một số: 4; Mẫu số bằng 0: 7; Thiếu chiều line_amount: 15; TypeError: '>=' not supported between instances of 'datetime.date' and 'int': 10; TypeError: Invalid comparison between dtype=str and int: 1; Tên thực thể không duy nhất: 15; ValidationError: 1 validation error for QuerySpec: 4; ValueError: Membership filter requires scalar values: 5 |
| dev_006 | 367 | 188 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 4; Cần một chiều ngày: 6; JSONDecodeError: Expecting property name enclosed in double quotes: line 122 column 14 (char 2444): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3179 (char 3178): 1; Không tìm thấy thực thể chắc chắn: 26; Kết quả không phải một số: 13; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 10; Phần trăm thiếu phép so sánh hoặc tỉ trọng: 7; Số đo chưa định nghĩa: debt_outstanding: 1; Số đo chưa định nghĩa: debt_remaining_at_end: 6; Thiếu bảng tồn kho: 34; Thiếu chiều base_unit: 5; Thiếu chiều nhóm: 5; Thiếu lots.received_date: 26; TypeError: '<' not supported between instances of 'Timestamp' and 'str': 2; ValidationError: 1 validation error for QuerySpec: 20; ValueError: Membership filter requires scalar values: 4; ValueError: Scalar filter requires one value: 12 |
| dev_007 | 232 | 68 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; Không tìm thấy thực thể chắc chắn: 6; Thiếu bảng tồn kho: 10; Thiếu chiều unit: 3; Thiếu giờ tạo đơn: 25; Thiếu qty_base: 7; ValidationError: 1 validation error for QuerySpec: 15 |
| dev_008 | 319 | 176 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 6; Cần một chiều ngày: 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 163 column 18 (char 3064): 1; JSONDecodeError: Expecting value: line 199 column 15 (char 3283): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3199): 1; JSONDecodeError: Expecting value: line 202 column 7 (char 3205): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2533 (char 2532): 1; JSONDecodeError: Unterminated string starting at: line 1 column 2826 (char 2825): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3350 (char 3349): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3372 (char 3371): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3602 (char 3601): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3862 (char 3861): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3944 (char 3943): 1; JSONDecodeError: Unterminated string starting at: line 164 column 16 (char 3339): 1; JSONDecodeError: Unterminated string starting at: line 165 column 17 (char 3160): 1; JSONDecodeError: Unterminated string starting at: line 173 column 14 (char 3257): 1; JSONDecodeError: Unterminated string starting at: line 21 column 2965 (char 3342): 1; JSONDecodeError: Unterminated string starting at: line 267 column 5 (char 3011): 1; JSONDecodeError: Unterminated string starting at: line 91 column 41 (char 2720): 1; Không có đối tượng phù hợp: 6; Không tìm thấy thực thể chắc chắn: 36; Kết quả không phải một số: 7; LLM unanswerable chưa được kiểm chứng: 9; Thiếu bảng tồn kho: 17; Thiếu chiều line_amount: 18; Thiếu chiều nhóm: 1; Thiếu chiều qty: 1; Thiếu giờ tạo đơn: 15; Thiếu qty_base: 10; Thiếu unit_price: 1; TypeError: '>=' not supported between instances of 'datetime.date' and 'int': 1; TypeError: '>=' not supported between instances of 'str' and 'float': 1; TypeError: '>=' not supported between instances of 'str' and 'int': 11; TypeError: Invalid comparison between dtype=datetime64[us] and int: 2; TypeError: Invalid comparison between dtype=str and int: 8; Tên thực thể không duy nhất: 1; ValidationError: 1 validation error for QuerySpec: 4; ValueError: Membership filter requires scalar values: 3 |
| dev_009 | 105 | 0 | none |
| dev_010 | 284 | 11 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 3; Mẫu số bằng 0: 4; Số đo chưa định nghĩa: debt_remaining_at_end: 3; ValueError: Scalar filter requires one value: 1 |
| dev_011 | 140 | 60 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 2; JSONDecodeError: Unterminated string starting at: line 1 column 3829 (char 3828): 1; Không tìm thấy thực thể chắc chắn: 25; Tên thực thể không duy nhất: 29; ValueError: Scalar filter requires one value: 3 |
| dev_012 | 10 | 240 | Cần tên bảng other_*: 7; JSONDecodeError: Unterminated string starting at: line 119 column 5 (char 2279): 1; JSONDecodeError: Unterminated string starting at: line 119 column 7 (char 2459): 2; JSONDecodeError: Unterminated string starting at: line 192 column 5 (char 2729): 1; KeyError: 'table': 6; Không tìm thấy thực thể chắc chắn: 53; LLM unanswerable chưa được kiểm chứng: 32; Mẫu số bằng 0: 5; Thiếu chiều nhóm: 2; Thiếu chiều staff_id: 13; Thiếu khả năng chưa chứng minh thiếu nguồn: deliveries.delivery_date: 4; Thiếu line_amount: 80; Tên thực thể không duy nhất: 14; ValidationError: 1 validation error for QuerySpec: 10; ValidationError: 2 validation errors for QuerySpec: 5; ValueError: Membership filter requires scalar values: 4; ValueError: Scalar filter requires one value: 1 |
| dev_013 | 89 | 196 | Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 4; Cần tên bảng other_*: 9; KeyError: 'table': 1; Không tìm thấy thực thể chắc chắn: 6; LLM unanswerable chưa được kiểm chứng: 5; Mẫu số bằng 0: 1; Thiếu chiều line_amount: 15; Thiếu chiều registered_date: 15; Thiếu line_amount: 118; Tên thực thể không duy nhất: 16; ValidationError: 1 validation error for QuerySpec: 5; ValueError: Scalar filter requires one value: 1 |
| dev_014 | 89 | 226 | Ambiguous: Tên thực thể trong câu hỏi không duy nhất: 1; Cần kiểu danh sách hoặc bảng cho nhiều nhóm: 7; JSONDecodeError: Expecting property name enclosed in double quotes: line 117 column 29 (char 2429): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 18 (char 2378): 1; JSONDecodeError: Expecting property name enclosed in double quotes: line 120 column 20 (char 2560): 2; JSONDecodeError: Expecting property name enclosed in double quotes: line 124 column 24 (char 2094): 1; JSONDecodeError: Expecting value: line 217 column 10 (char 2685): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3054 (char 3053): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3421 (char 3420): 2; JSONDecodeError: Unterminated string starting at: line 1 column 3469 (char 3468): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3505 (char 3504): 1; JSONDecodeError: Unterminated string starting at: line 1 column 3558 (char 3557): 1; JSONDecodeError: Unterminated string starting at: line 118 column 12 (char 2277): 2; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2439): 1; JSONDecodeError: Unterminated string starting at: line 118 column 14 (char 2455): 1; JSONDecodeError: Unterminated string starting at: line 205 column 7 (char 2629): 1; Không có đối tượng phù hợp: 1; Không tìm thấy thực thể chắc chắn: 49; LLM unanswerable chưa được kiểm chứng: 22; Số đo chưa định nghĩa: debt_amount: 1; Thiếu chiều line_amount: 5; Thiếu line_amount: 80; Tên thực thể không duy nhất: 16; ValidationError: 1 validation error for QuerySpec: 20; ValueError: Membership filter requires scalar values: 1; ValueError: Scalar filter requires one value: 5 |

## Train evaluation and verification

Original `train_r1`:

PA = 0.436
N = 3000; correct = 1755; wrong = 447; abstain = 798

Calibrated `train_r1_t11`:

PA = 0.444
N = 3000; correct = 1787; wrong = 455; abstain = 758

Train calibration is an in-sample training fit, not held-out performance. No public evaluation was run.

Validation: 174 existing and synthetic regression tests passed. `git diff --check` passed. Replay commands use `--n 5 --workers 4`; the existing executor keeps one shop resident under the RAM ceiling. No models were downloaded, no generation was requested, and nothing was pushed.

Artifacts: `artifacts/task11/` and `artifacts/runs/{public,train}_r1_t11/`. Repository `.git` is read-only in this session. The local commit is created using `/tmp/datamate-task11.git`, on named branch `task11/label-free-diagnostics`, and exported as `artifacts/task11/task11-label-free-diagnostics.bundle`. The exact commit ID and bundle verification are recorded in `artifacts/task11/commit.txt`. No push.
