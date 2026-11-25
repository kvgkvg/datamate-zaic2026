# TASK 17 results

Train LOSO OOF PA improves from **0.667333 to 0.674333 (+0.007000)** with one generic comparator-family correction. Correct/wrong/abstain change from 2273/271/456 to 2285/262/453 out of 3000 questions. Eight shops improve; no shop declines. No LLM regeneration is required.

## Taxonomy

Every one of the 727 wrong or abstained archived OOF questions has exactly one primary assignment. Only train questions and train answers are used. 144 assignments have mechanical witnesses; the remaining 583 are explicitly marked inferred. Inferred canonical-data cases are missing-table/field or unanimous scalar-total hypotheses, not proof against raw source rows. Remaining spec assignments are plan-semantic hypotheses, not a claim that the engine was independently proven correct for every plan. Coexisting causes remain possible. Full question, reference, prediction, candidate, evidence, confidence and sample error/measure counts are in [TASK_17_taxonomy.jsonl](TASK_17_taxonomy.jsonl).

Assignment precedence: correct withheld candidate → correct sample outside the winner → value-preserving format witness → explicit comparator mismatch → collection cardinality / aggregate-operation gap → wrong purchase/size plan → missing canonical capability → dominant entity failure → unverified missing information → simple scalar data hypothesis with independently matching period → remaining spec hypothesis. The source code records the detailed predicates. Tied votes count as vote splits. Format witnesses must pass the official scorer after projecting existing values; they do not synthesize values.

**PA impact is an oracle repair ceiling**, not measured recovery: correcting a wrong answer gains 2/N; answering an abstention correctly gains 1/N. N is 3,000 throughout the taxonomy tables. The ceilings sum to the distance from baseline PA to 1; they must not be interpreted as independently attainable fixes.

| Cause | N | Wrong | Abstain | Mechanical | Oracle PA gain |
|---|---:|---:|---:|---:|---:|
| spec_wrong | 415 | 231 | 184 | 9 | +0.215333 |
| engine_gap | 176 | 25 | 151 | 31 | +0.067000 |
| entity_resolution | 9 | 0 | 9 | 0 | +0.003000 |
| answer_format | 15 | 2 | 13 | 15 | +0.005667 |
| canon_data | 23 | 10 | 13 | 0 | +0.011000 |
| calibration_abstain | 56 | 0 | 56 | 56 | +0.018667 |
| vote_split | 33 | 3 | 30 | 33 | +0.012000 |

### Per reference answer type

Cells are **failure count / oracle contribution to overall PA**. Zero-failure shops are included.

| Group | spec_wrong | engine_gap | entity_resolution | answer_format | canon_data | calibration_abstain | vote_split |
|---|---:|---:|---:|---:|---:|---:|---:|
| boolean | 0 / +0.000000 | 10 / +0.005333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 1 / +0.000333 |
| date | 17 / +0.009667 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 1 / +0.000333 | 1 / +0.000333 |
| list | 76 / +0.039333 | 0 / +0.000000 | 2 / +0.000667 | 13 / +0.004333 | 10 / +0.003333 | 3 / +0.001000 | 3 / +0.001000 |
| number | 239 / +0.119333 | 87 / +0.029667 | 6 / +0.002000 | 0 / +0.000000 | 12 / +0.007333 | 39 / +0.013000 | 15 / +0.005000 |
| percent | 27 / +0.017000 | 56 / +0.024333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 3 / +0.001000 | 12 / +0.005000 |
| string | 19 / +0.009667 | 0 / +0.000000 | 0 / +0.000000 | 2 / +0.001333 | 0 / +0.000000 | 7 / +0.002333 | 1 / +0.000333 |
| table | 18 / +0.009667 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 |
| unanswerable | 19 / +0.010667 | 23 / +0.007667 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 |

### Per shop

Cells are **failure count / oracle contribution to overall PA**. Zero-failure shops are included.

| Group | spec_wrong | engine_gap | entity_resolution | answer_format | canon_data | calibration_abstain | vote_split |
|---|---:|---:|---:|---:|---:|---:|---:|
| biz_101 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_102 | 9 / +0.005333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_103 | 9 / +0.005333 | 22 / +0.008667 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 2 / +0.000667 | 1 / +0.000333 |
| biz_104 | 17 / +0.009000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 1 / +0.000333 | 1 / +0.000333 |
| biz_105 | 34 / +0.019667 | 9 / +0.004333 | 0 / +0.000000 | 0 / +0.000000 | 10 / +0.006667 | 4 / +0.001333 | 8 / +0.002667 |
| biz_106 | 43 / +0.022333 | 8 / +0.003333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 |
| biz_107 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_108 | 12 / +0.004667 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_109 | 24 / +0.011667 | 9 / +0.003333 | 1 / +0.000333 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 |
| biz_110 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_111 | 21 / +0.010667 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 2 / +0.000667 | 1 / +0.000667 |
| biz_112 | 18 / +0.010000 | 19 / +0.006333 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 2 / +0.000667 | 0 / +0.000000 |
| biz_113 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 |
| biz_114 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_115 | 2 / +0.001333 | 10 / +0.003333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 |
| biz_116 | 5 / +0.002667 | 8 / +0.002667 | 1 / +0.000333 | 1 / +0.000333 | 0 / +0.000000 | 3 / +0.001000 | 2 / +0.000667 |
| biz_117 | 22 / +0.010667 | 12 / +0.004333 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 3 / +0.001000 |
| biz_118 | 17 / +0.009333 | 26 / +0.009000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 |
| biz_119 | 14 / +0.008000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 10 / +0.003333 | 0 / +0.000000 |
| biz_120 | 21 / +0.010000 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000667 | 0 / +0.000000 | 7 / +0.002333 | 2 / +0.000667 |
| biz_121 | 19 / +0.008333 | 10 / +0.004000 | 1 / +0.000333 | 0 / +0.000000 | 6 / +0.002000 | 7 / +0.002333 | 3 / +0.001000 |
| biz_122 | 7 / +0.004667 | 11 / +0.004667 | 0 / +0.000000 | 1 / +0.000333 | 5 / +0.001667 | 0 / +0.000000 | 2 / +0.001333 |
| biz_123 | 37 / +0.018000 | 7 / +0.003000 | 1 / +0.000333 | 1 / +0.000333 | 0 / +0.000000 | 3 / +0.001000 | 1 / +0.000333 |
| biz_124 | 33 / +0.016000 | 10 / +0.004667 | 0 / +0.000000 | 1 / +0.000333 | 2 / +0.000667 | 0 / +0.000000 | 1 / +0.000333 |
| biz_125 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_126 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_127 | 13 / +0.008000 | 0 / +0.000000 | 1 / +0.000333 | 3 / +0.001000 | 0 / +0.000000 | 2 / +0.000667 | 3 / +0.001000 |
| biz_128 | 17 / +0.008333 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000667 | 0 / +0.000000 | 6 / +0.002000 | 0 / +0.000000 |
| biz_129 | 10 / +0.005667 | 0 / +0.000000 | 0 / +0.000000 | 1 / +0.000333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 |
| biz_130 | 10 / +0.005333 | 15 / +0.005333 | 0 / +0.000000 | 0 / +0.000000 | 0 / +0.000000 | 4 / +0.001333 | 3 / +0.001000 |

### Five examples per cause

Examples favor mechanical evidence and distinct shops. Full, untruncated records are in the linked taxonomy.

**spec_wrong**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_2b36065a8adc / biz_103 | So với cùng kỳ tháng trước, dthu từ đầu tháng này đến hết hnay tăng hay giảm bao nhiêu % | {"id": "q_2b36065a8adc", "business_id": "biz_103", "type": "unanswerable", "reason": "Kỳ hoàn toàn ngoài khoả… → {"id": "q_2b36065a8adc", "type": "percent", "answer": 0.92, "alias": []} | mechanical: Question explicitly names same period last month; majority specs instead name same period last year. |
| q_4c7f65214480 / biz_106 | xem giup so voi cung ky th truoc, doanh thu tu dau thang nay den het hom nay tang hay giam bn % | {"id": "q_4c7f65214480", "business_id": "biz_106", "type": "percent", "answer": 15.31} → {"id": "q_4c7f65214480", "type": "percent", "answer": -3.33, "alias": []} | mechanical: Question explicitly names same period last month; majority specs instead name same period last year. |
| q_657bc80121e8 / biz_109 | So với cùng kỳ tháng trước, doanh thu từ đầu tháng này đến hết hôm nay tăng hay giảm bao nhiêu %? | {"id": "q_657bc80121e8", "business_id": "biz_109", "type": "unanswerable", "reason": "Kỳ hoàn toàn ngoài khoả… → {"id": "q_657bc80121e8", "type": "percent", "answer": 8.99, "alias": []} | mechanical: Question explicitly names same period last month; majority specs instead name same period last year. |
| q_de90d8e4c393 / biz_121 | dthu tu dau thang nay den het hnay tang hay giam bn phan tram so voi cung ky thang trc | {"id": "q_de90d8e4c393", "business_id": "biz_121", "type": "percent", "answer": 10.91} → {"id": "q_de90d8e4c393", "type": "percent", "answer": 22.11, "alias": []} | mechanical: Question explicitly names same period last month; majority specs instead name same period last year. |
| q_7ebd4d633970 / biz_122 | So với cùng kỳ tháng trước, doanh thu từ đầu tháng này đến hết hôm nay tăng hay giảm bao nhiêu %? | {"id": "q_7ebd4d633970", "business_id": "biz_122", "type": "percent", "answer": 13.34} → {"id": "q_7ebd4d633970", "type": "percent", "answer": 4.8, "alias": []} | mechanical: Question explicitly names same period last month; majority specs instead name same period last year. |

**engine_gap**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_238225519d3a / biz_103 | giai đoạn từ 25/06/2026 đến heets 01/07/2026 có tổng cộng mấy mặt hàng ees, bán ko dc món nào hả | {"id": "q_238225519d3a", "business_id": "biz_103", "type": "abstain"} → {"id": "q_238225519d3a", "type": "number", "answer": 1, "alias": []} | mechanical: Collection measure with numeric output has no cardinality reduction. |
| q_05aca83bd353 / biz_115 | Trong giai đoạn từ 20/10/2025 đến hết 26/10/2025, bao nhiêu mặt hàng bị ế nhỉ? | {"id": "q_05aca83bd353", "business_id": "biz_115", "type": "abstain"} → {"id": "q_05aca83bd353", "type": "number", "answer": 4, "alias": []} | mechanical: Collection measure with numeric output has no cardinality reduction. |
| q_287292f3f5e1 / biz_116 | trong giai đoạn từ 20/06/2026 đến hết 26/06/2026, bnhiu mặt hàng bị ế | {"id": "q_287292f3f5e1", "business_id": "biz_116", "type": "abstain"} → {"id": "q_287292f3f5e1", "type": "number", "answer": 1, "alias": []} | mechanical: Collection measure with numeric output has no cardinality reduction. |
| q_607f89f0a1de / biz_117 | 7 ngày gần nhất, cửa hàng có mấy mặt hàng ế hẳn, ko ai mua cái nào? | {"id": "q_607f89f0a1de", "business_id": "biz_117", "type": "abstain"} → {"id": "q_607f89f0a1de", "type": "number", "answer": 0, "alias": []} | mechanical: Collection measure with numeric output has no cardinality reduction. |
| q_2b49741de9fa / biz_118 | giai đoạn từ 13/03/2026 đến hết 19/03/2026 có tổng cộng mấy mặt hàng ế, bán không đc cái nào | {"id": "q_2b49741de9fa", "business_id": "biz_118", "type": "abstain"} → {"id": "q_2b49741de9fa", "type": "number", "answer": 2, "alias": []} | mechanical: Collection measure with numeric output has no cardinality reduction. |

**entity_resolution**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_e1805ac91273 / biz_109 | thang 2/2025 cua hang nhap nuoc lau san sunlight 1L binh quan bnhiu tien mot thung z | {"id": "q_e1805ac91273", "business_id": "biz_109", "type": "abstain"} → {"id": "q_e1805ac91273", "type": "number", "answer": 368727, "alias": []} | inferred: Entity resolution is the dominant failed boundary: Ambiguous: Tên thực thể không duy nhất |
| q_d1afd5b54439 / biz_111 | Quán bán đc bao nhiêu ly size M trong tháng 2/2026, cộng mọi món | {"id": "q_d1afd5b54439", "business_id": "biz_111", "type": "abstain"} → {"id": "q_d1afd5b54439", "type": "number", "answer": 2687, "alias": []} | inferred: Entity resolution is the dominant failed boundary: Ambiguous: Không tìm thấy thực thể chắc chắn |
| q_b376cbe01666 / biz_112 | tháng này, bạch hùng ngân ghi nợ thêm bn tiền và đã trả nợ được bao nhiêu | {"id": "q_b376cbe01666", "business_id": "biz_112", "type": "abstain"} → {"id": "q_b376cbe01666", "type": "unanswerable", "answer": null, "alias": []} | inferred: Entity resolution is the dominant failed boundary: Ambiguous: Không tìm thấy thực thể chắc chắn |
| q_8e67014c87fb / biz_116 | tháng 2/2026 bán thép hộp 40x80 dày 1.4mm cây 6m dc bao nhiêu tiền | {"id": "q_8e67014c87fb", "business_id": "biz_116", "type": "abstain"} → {"id": "q_8e67014c87fb", "type": "number", "answer": 12710000, "alias": []} | inferred: Entity resolution is the dominant failed boundary: Ambiguous: Tên thực thể không duy nhất |
| q_3e69edbe4dc2 / biz_117 | cuoi ngay hom nay da 4x6 con may xe 4m3 chan, may m3 le | {"id": "q_3e69edbe4dc2", "business_id": "biz_117", "type": "abstain"} → {"id": "q_3e69edbe4dc2", "type": "list", "answer": [9, 3], "alias": []} | inferred: Entity resolution is the dominant failed boundary: Ambiguous: Tên thực thể không duy nhất |

**answer_format**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_4f742bfda263 / biz_103 | 5 khach co tong tien mua cao nhat tuan roi la ai | {"id": "q_4f742bfda263", "business_id": "biz_103", "type": "abstain"} → {"id": "q_4f742bfda263", "type": "list", "answer": ["Thái Sơn Sơn", "Đỗ Bảo Long", "Đỗ Duy Khánh", "Tống Hùng… | mechanical: table_column_to_list: value projection passes official scorer. |
| q_37177a05844b / biz_104 | 5 khách hàng có tổng tiền mua cao nhất tháng 9/2025 là ai? | {"id": "q_37177a05844b", "business_id": "biz_104", "type": "abstain"} → {"id": "q_37177a05844b", "type": "list", "answer": ["Thân Anh An", "Tăng Đức Hải", "Lý Khánh Đức", "Bùi Thanh… | mechanical: table_column_to_list: value projection passes official scorer. |
| q_6498fc77c501 / biz_108 | cho tôi 5 khách mua nhìu tiền nhất tháng 1/2025 | {"id": "q_6498fc77c501", "business_id": "biz_108", "type": "abstain"} → {"id": "q_6498fc77c501", "type": "list", "answer": ["Chung Mai Châu", "Đoàn Bích Khoa", "Hứa Bích An", "Trần … | mechanical: table_column_to_list: value projection passes official scorer. |
| q_a7fe3e9336ec / biz_109 | 5 khách hàng có tổng tiền mua cao nhất tháng 1/2025 là ai? | {"id": "q_a7fe3e9336ec", "business_id": "biz_109", "type": "abstain"} → {"id": "q_a7fe3e9336ec", "type": "list", "answer": ["Lê Dương Ngân", "Hồ Dũng Thảo", "Triệu Cường Huy", "Lưu … | mechanical: table_column_to_list: value projection passes official scorer. |
| q_e3ffb2e7d71b / biz_116 | cho toi 3 khach mua nhiu tien nhat thang 6/2025 | {"id": "q_e3ffb2e7d71b", "business_id": "biz_116", "type": "abstain"} → {"id": "q_e3ffb2e7d71b", "type": "list", "answer": ["Bùi Đức Hiếu", "Đoàn Sơn Linh", "Đỗ Tâm Ngân"], "alias":… | mechanical: table_column_to_list: value projection passes official scorer. |

**canon_data**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_06e8d7da339d / biz_105 | Tuần trước doanh thu bình quân mỗi đơn là bao nhiêu | {"id": "q_06e8d7da339d", "business_id": "biz_105", "type": "number", "answer": 391336} → {"id": "q_06e8d7da339d", "type": "number", "answer": 72137, "alias": []} | inferred: Unanimous unfiltered scalar, with independently matching question period, disagrees with train; canonical amounts/grain suspected (no raw-source proof). |
| q_302e0a7d6e89 / biz_121 | Tồn kho Air-X 80mg viên nhai hộp 10 vỉ x 10 viên cuối ngày hôm nay được mấy vỉ chẵn và mấy viên lẻ? | {"id": "q_302e0a7d6e89", "business_id": "biz_121", "type": "abstain"} → {"id": "q_302e0a7d6e89", "type": "list", "answer": [8, 8], "alias": []} | inferred: Answerable train concept, but required canonical table/field is missing: Unanswerable: Thiếu bảng tồn kho |
| q_20e776dd4755 / biz_122 | tồn kho Telfast HD 180mg hộp 3 vỉ x 10 viên cuoois ngày hôm nay dc mấy hộp chẵn và mấy viên lẻ vậy | {"id": "q_20e776dd4755", "business_id": "biz_122", "type": "abstain"} → {"id": "q_20e776dd4755", "type": "list", "answer": [5, 13], "alias": []} | inferred: Answerable train concept, but required canonical table/field is missing: Unanswerable: Thiếu bảng tồn kho |
| q_64d1626a754c / biz_124 | het ngay 25/05/2026, so hang con trong kho dang bao nhieu tien, tinh theo gia von do | {"id": "q_64d1626a754c", "business_id": "biz_124", "type": "abstain"} → {"id": "q_64d1626a754c", "type": "number", "answer": 134198773, "alias": []} | inferred: Answerable train concept, but required canonical table/field is missing: Unanswerable: Thiếu cost_base |
| q_2b96cf7eb6b3 / biz_105 | Cho mình biết doanh thu tháng 1/2026. | {"id": "q_2b96cf7eb6b3", "business_id": "biz_105", "type": "number", "answer": 788374400} → {"id": "q_2b96cf7eb6b3", "type": "number", "answer": 389514000, "alias": []} | inferred: Unanimous unfiltered scalar, with independently matching question period, disagrees with train; canonical amounts/grain suspected (no raw-source proof). |

**calibration_abstain**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_0a0038f69d4e / biz_103 | Từ tháng 8/2025 tới tháng 10/2025, tháng nào cửa hàng bán được nhiều tiền nhất? | {"id": "q_0a0038f69d4e", "business_id": "biz_103", "type": "abstain"} → {"id": "q_0a0038f69d4e", "type": "date", "answer": "2025-10", "alias": []} | mechanical: Officially correct candidate withheld; share=0.9 |
| q_57f455ec2a53 / biz_104 | Doanh thu của Cold brew (M) trong tháng 9 năm 2025 là bao nhiêu? | {"id": "q_57f455ec2a53", "business_id": "biz_104", "type": "abstain"} → {"id": "q_57f455ec2a53", "type": "number", "answer": 5073000, "alias": []} | mechanical: Officially correct candidate withheld; share=0.6 |
| q_18d173308b03 / biz_105 | Tháng 6/2025 ai mua hàng nhiều tiền nhất? | {"id": "q_18d173308b03", "business_id": "biz_105", "type": "abstain"} → {"id": "q_18d173308b03", "type": "string", "answer": "Trịnh Thanh Dương", "alias": []} | mechanical: Officially correct candidate withheld; share=0.5 |
| q_b710460c01da / biz_106 | e thang 7/2026 khach cao thu hanh ghi no them bao nhieu va tra no dc bao nhieu? ghi hai so theo thu tu: no them, tra duoc | {"id": "q_b710460c01da", "business_id": "biz_106", "type": "abstain"} → {"id": "q_b710460c01da", "type": "list", "answer": [17000, 8500], "alias": []} | mechanical: Officially correct candidate withheld; share=0.7 |
| q_586017a88642 / biz_111 | Tháng 1/2026 doanh thu các đơn bán qua Zalo OA được bao nhiêu? | {"id": "q_586017a88642", "business_id": "biz_111", "type": "abstain"} → {"id": "q_586017a88642", "type": "number", "answer": 12198500, "alias": []} | mechanical: Officially correct candidate withheld; share=0.7 |

**vote_split**

| ID / shop | Question | Prediction → reference | Evidence |
|---|---|---|---|
| q_4bf0ba4d3872 / biz_103 | Doanh thu từ đầu tháng này đến hết hôm nay tăng hay giảm bao nhiêu phần trăm so với cùng kỳ tháng trước nhỉ? | {"id": "q_4bf0ba4d3872", "business_id": "biz_103", "type": "abstain"} → {"id": "q_4bf0ba4d3872", "type": "percent", "answer": 9.64, "alias": []} | mechanical: Officially correct cached sample exists, but candidate is not correct (including tied votes). |
| q_f71cc29e045f / biz_104 | cho tôi 3 khách mua nhiều tieenf nhất tháng 1/2026 | {"id": "q_f71cc29e045f", "business_id": "biz_104", "type": "abstain"} → {"id": "q_f71cc29e045f", "type": "list", "answer": ["Kiều Khoa Thu", "Kiều Thắng Linh", "Cao Thắng Phong"], "… | mechanical: Officially correct cached sample exists, but candidate is not correct (including tied votes). |
| q_20cfa482235e / biz_105 | coi giùm tháng 5/2026 cuwar hàng nhập nhiều tiền hàng nhất từ nhaf cung cấp nào | {"id": "q_20cfa482235e", "business_id": "biz_105", "type": "abstain"} → {"id": "q_20cfa482235e", "type": "string", "answer": "Cty Thân Ngọc", "alias": []} | mechanical: Officially correct cached sample exists, but candidate is not correct (including tied votes). |
| q_556e98bb4ca9 / biz_109 | Cho tôi biết tháng này khách Lê Bảo Hoàng nợ thêm bao nhiêu tiền, đã trả bớt nợ đc bao nhiêu | {"id": "q_556e98bb4ca9", "business_id": "biz_109", "type": "abstain"} → {"id": "q_556e98bb4ca9", "type": "list", "answer": [77000, 25766], "alias": []} | mechanical: Officially correct cached sample exists, but candidate is not correct (including tied votes). |
| q_dbb72e9c73f1 / biz_111 | doanh thu nhom hang tra chiem bao nhiu phan tram tong doanh thu thang 2 nam 2025 z | {"id": "q_dbb72e9c73f1", "business_id": "biz_111", "type": "percent", "answer": 21.12} → {"id": "q_dbb72e9c73f1", "type": "percent", "answer": 18.92, "alias": []} | mechanical: Officially correct cached sample exists, but candidate is not correct (including tied votes). |

## Chosen fix

`spec_wrong` has the largest assigned oracle PA opportunity. Within it, explicit comparator-family disagreement supplies a mechanically demonstrable, generic repair. The adapter now maps “cùng kỳ tháng trước” to `compare_to.kind=previous` and “cùng kỳ năm trước” to `same_period_last_year`, only for existing diff/pct_change/ratio comparisons with one unambiguous explicit family. The existing month-to-date comparison engine supplies the previous month window and clamps its endpoint. Both family mentions together are left unchanged. Other comparison families retain their existing behavior. The rule uses language semantics only: no shop IDs, question IDs, reference values, dates or amounts. All other runtime changes are confined to reporting/replay scripts and synthetic tests.

The taxonomy ceiling does not establish that one fix recovers all spec errors or that this is the globally optimal fix. Two diagnostic calibration probes were rejected before implementation: semantic-kind threshold strata scored 0.662000 and a successful-sample vote denominator scored 0.656333. Neither probe modified production calibration or run artifacts. No speculative calibration change was retained.

## Leave-one-shop-out measurement

The baseline calibration family `type_provenance_entity` is fixed before replay; baseline LOSO refitting must exactly reconstruct all archived OOF predictions. Each fold then fits new thresholds exclusively on the other shops and scores its held-out shop. The same official single-prediction scorer is used before and after; model families are not reselected. The fix was discovered on these train errors, so feature/fix selection optimism remains; this is not a new untouched test set.

479 cached post-NLU sample specs across 48 questions were changed. Only compare_to and a conflicting compare_period are edited; every changed original spec is first re-executed and must match its archived answer exactly. Unchanged sample records are preserved, and their candidates/features must reproduce archived votes. No raw shop is rebuilt. No sampling, downloads or model inference occurs. Replay ran sequentially in 66.35 seconds, with peak process RSS 1090.5 MiB, below 14 GiB. Only one canonical shop is resident at a time. Original run/spec/calibration files pass SHA-256 preservation checks.

| Shop | N | OOF before | OOF after | Delta | After correct / wrong / abstain |
|---|---:|---:|---:|---:|---|
| biz_101 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_102 | 119 | 0.865546 | 0.865546 | +0.000000 | 110 / 7 / 2 |
| biz_103 | 119 | 0.613445 | 0.689076 | +0.075630 | 89 / 7 / 23 |
| biz_104 | 119 | 0.747899 | 0.747899 | +0.000000 | 99 / 10 / 10 |
| biz_105 | 119 | 0.126050 | 0.126050 | +0.000000 | 54 / 39 / 26 |
| biz_106 | 119 | 0.344538 | 0.361345 | +0.016807 | 68 / 25 / 26 |
| biz_107 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_108 | 119 | 0.873950 | 0.873950 | +0.000000 | 106 / 2 / 11 |
| biz_109 | 118 | 0.593220 | 0.610169 | +0.016949 | 83 / 11 / 24 |
| biz_110 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_111 | 118 | 0.686441 | 0.686441 | +0.000000 | 93 / 12 / 13 |
| biz_112 | 118 | 0.559322 | 0.559322 | +0.000000 | 78 / 12 / 28 |
| biz_113 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_114 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_115 | 118 | 0.872881 | 0.872881 | +0.000000 | 105 / 2 / 11 |
| biz_116 | 118 | 0.805085 | 0.805085 | +0.000000 | 98 / 3 / 17 |
| biz_117 | 118 | 0.584746 | 0.593220 | +0.008475 | 81 / 11 / 26 |
| biz_118 | 118 | 0.525424 | 0.525424 | +0.000000 | 74 / 12 / 32 |
| biz_119 | 118 | 0.703390 | 0.703390 | +0.000000 | 93 / 10 / 15 |
| biz_120 | 118 | 0.652542 | 0.652542 | +0.000000 | 87 / 10 / 21 |
| biz_121 | 118 | 0.542373 | 0.559322 | +0.016949 | 73 / 7 / 38 |
| biz_122 | 118 | 0.677966 | 0.694915 | +0.016949 | 93 / 11 / 14 |
| biz_123 | 118 | 0.415254 | 0.415254 | +0.000000 | 68 / 19 / 31 |
| biz_124 | 118 | 0.440678 | 0.457627 | +0.016949 | 72 / 18 / 28 |
| biz_125 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_126 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_127 | 118 | 0.720339 | 0.720339 | +0.000000 | 96 / 11 / 11 |
| biz_128 | 118 | 0.720339 | 0.720339 | +0.000000 | 94 / 9 / 15 |
| biz_129 | 118 | 0.847458 | 0.847458 | +0.000000 | 107 / 7 / 4 |
| biz_130 | 118 | 0.669492 | 0.677966 | +0.008475 | 87 / 7 / 24 |

## Reproduction and verification

```bash
.venv/bin/python -m scripts.task17_audit
.venv/bin/python -m scripts.task17_replay
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m scripts.task17_report
```

Required suite: **277 tests passed**. Synthetic regressions cover month/year family selection, shorthand, conflicting families, noncomparisons, month-to-date arithmetic, replay field isolation, audit precedence and value-equivalence witnesses. `git diff --check` passed. The suite installs its process-wide forbidden-reference audit hook before other tests. No submission gold or public labels were opened and no public evaluation was performed.

Portable summary, per-fold calibrations, OOF predictions and input hashes are in [TASK_17_metrics.json](TASK_17_metrics.json). Detailed runtime artifacts remain under `artifacts/task17/`: `taxonomy_summary.json`, `replay/exec.jsonl`, `replay/calib.json`, `replay/pred_train_oof.jsonl`, `replay/replay.json` and `tests.log`. Active canon/profiles and the original train_r4x10 artifacts remain unchanged. No cloud script or launch is needed for this fix.

## Delivery limitation

Workspace `.git` is read-only, so the commit is prepared on `main` in `/tmp/datamate-task17-delivery`. The requested push authenticated through a temporary `GIT_ASKPASS` helper using `GH_TOKEN` loaded from `.env`; the helper contains no token and was removed afterwards. The push failed before authentication because the shell cannot resolve `github.com`. The connected GitHub fallback returned 404 for this repository. Remote `main` has not been updated or verified. The local workspace consequently retains its original HEAD and working-file changes. The completed commit is preserved in `artifacts/task17/task17.bundle`; `artifacts/task17/commit.txt` records its SHA. Run `bash artifacts/task17/push.sh` from this workspace when shell network access is available; it retries a normal fast-forward push using `GIT_ASKPASS` and verifies remote `main`.
