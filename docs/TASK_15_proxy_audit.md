# TASK 15 per-question train proxy audit

Every baseline wrong/abstained OOF question is included. Primary causes are reviewed hypotheses; coexisting data and plan defects can prevent recovery. Before/after outcomes in the results report test the repairs, not all hypotheses. No public labels are loaded.

| Shop | Question ID | Baseline | Primary cause | Evidence / generic repair layer |
|---|---|---|---|---|
| biz_105 | q_02ed16421456 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn → prompt |
| biz_105 | q_06e8d7da339d | wrong | parse | Generated measures: avg_order_value → canon builder / profiler |
| biz_105 | q_114c372f1eef | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_1367a63a409f | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_14d138cb0a76 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_179b70dee72f | abstain | LLM spec | ValueError: Membership filter requires scalar values; Unanswerable: Thiếu chiều line_amount; JSONDecodeError: Unterminated string starting at: line 1 column 7689 (char 7688) → prompt |
| biz_105 | q_18d173308b03 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 8231 (char 8230); Unanswerable: Thiếu chiều nhóm; JSONDecodeError: Unterminated string starting at: line 1 column 7868 (char 7867) → prompt |
| biz_105 | q_1c4d072b63b0 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_1fe312ba9eed | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_20cfa482235e | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_281d6d8a83c6 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_2b96cf7eb6b3 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_2c664c3eaf2c | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_31e44b253383 | wrong | period | Generated measures: qty_sold_base → prompt / NLU |
| biz_105 | q_338ae382671b | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_3ad4ff264376 | abstain | LLM spec | Unanswerable: Số đo chưa định nghĩa: customer_phone; Abstain: LLM unanswerable chưa được kiểm chứng → prompt |
| biz_105 | q_3bdc21e5f7f8 | abstain | LLM spec | Generated measures: payment_method_revenue, revenue → prompt |
| biz_105 | q_3edc92c7d0cb | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_4239d9d46ec8 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_4722c7644c0d | abstain | LLM spec | Unanswerable: Thiếu chiều nhóm → prompt |
| biz_105 | q_486e3139b1e7 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_4cd6d580fd0b | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_105 | q_4d18e8298871 | wrong | parse | Generated measures: avg_order_value → canon builder / profiler |
| biz_105 | q_4f4919db1974 | abstain | LLM spec | Unanswerable: Không có một giá duy nhất trong kỳ → prompt |
| biz_105 | q_576da3a138ac | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_5c87fb634a59 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_105 | q_5d6037d9c194 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_6c1ca5ce7bd4 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_7095290807ca | wrong | unit conversion | Generated measures: qty_sold_base → value-map / canon builder / engine measure |
| biz_105 | q_73f634377787 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_105 | q_79281eb9a5e5 | abstain | unit conversion | Unanswerable: Thiếu đơn vị lớn → value-map / canon builder / engine measure |
| biz_105 | q_7cc0801e4226 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_105 | q_81044c9adbba | wrong | period | Generated measures: qty_sold_base → prompt / NLU |
| biz_105 | q_81cd061af3ae | abstain | LLM spec | Unanswerable: Mẫu số bằng 0 → prompt |
| biz_105 | q_83ff27d651b0 | wrong | period | Generated measures: qty_sold_base → prompt / NLU |
| biz_105 | q_85d5016966f2 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 7922 (char 7921); JSONDecodeError: Unterminated string starting at: line 1 column 8096 (char 8095); Unanswerable: Thiếu chiều nhóm; JSONDecodeError: Unterminated string starting at: line 1 column 7991 (char 7990) → prompt |
| biz_105 | q_8abb824689fc | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_105 | q_8d5736c69340 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_8ee3f3222d9f | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_921850fde380 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_105 | q_982f5bc2303c | wrong | parse | Generated measures: avg_order_value → canon builder / profiler |
| biz_105 | q_9ebd7e03c206 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_aa246e13cdb9 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_105 | q_ab910254f626 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_105 | q_b3d541ac5f83 | wrong | LLM spec | Generated measures: payment_method_revenue → prompt |
| biz_105 | q_b6e73ed9e8e4 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_bab2bec0be28 | abstain | LLM spec | ValueError: Membership filter requires scalar values; Unanswerable: Thiếu chiều line_amount → prompt |
| biz_105 | q_c26a816e7c91 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_c2fc8ca094e5 | wrong | unit conversion | Generated measures: qty_sold_base → value-map / canon builder / engine measure |
| biz_105 | q_c625c2207845 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_c8a0338cf101 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_ca9498a0ddb3 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_cc8baa972e4f | wrong | period | Generated measures: qty_sold_base → prompt / NLU |
| biz_105 | q_cd79235ce4e8 | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_d2166f27f5e1 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_d345bddf40bc | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_d38db8d16c38 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_d99dcf9830b8 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_da1e65bdc743 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_dcf310850fd9 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_df2c3f7132ac | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_105 | q_e40f683db005 | wrong | parse | Generated measures: avg_order_value → canon builder / profiler |
| biz_105 | q_e4fe38fbebb9 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 7884 (char 7883); JSONDecodeError: Unterminated string starting at: line 1 column 8233 (char 8232); JSONDecodeError: Unterminated string starting at: line 1 column 8090 (char 8089) → prompt |
| biz_105 | q_e736042784fe | abstain | parse | Unanswerable: Thiếu giờ tạo đơn → canon builder / profiler |
| biz_105 | q_ea0e86f37bab | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_ea9608e77cc1 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_eba1987c1f68 | wrong | parse | Generated measures: revenue → canon builder / profiler |
| biz_105 | q_ebe4f9b3e3b7 | wrong | LLM spec | Generated measures: payment_method_revenue → prompt |
| biz_105 | q_ece3c46e24d3 | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_105 | q_f1c5c01b78e0 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_105 | q_f6e455c13726 | wrong | LLM spec | Generated measures: order_count → prompt |
| biz_105 | q_f8adca719b61 | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_105 | q_faf7802261fb | abstain | LLM spec | Generated measures: revenue → prompt |
| biz_105 | q_fe699a7dc387 | wrong | parse | Generated measures: avg_order_value → canon builder / profiler |
| biz_106 | q_0266c6b24cbf | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_05d6ddd737ed | abstain | LLM spec | Unanswerable: Cần chọn một mặt hàng → prompt |
| biz_106 | q_073aee886aef | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_106 | q_0794a9a26cef | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_0a6d039818f6 | abstain | parse | Unanswerable: Thiếu cost_base → canon builder / profiler |
| biz_106 | q_0bf10b77c2ba | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_0d5667212f41 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_153f4e995558 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_1885ab61433f | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_1af6e691fc94 | abstain | LLM spec | Abstain: LLM unanswerable chưa được kiểm chứng → prompt |
| biz_106 | q_1ccb81c372d3 | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_106 | q_1f99d93acad3 | abstain | measure semantics | Unanswerable: Thiếu chiều nhóm; Unanswerable: Thiếu chiều as_of → engine measure / prompt |
| biz_106 | q_23cea7790c35 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_25e68617a9f7 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_106 | q_32a692d7807b | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_106 | q_360f8795ce6c | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_106 | q_3a2bccc332db | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_4192ef63e140 | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_106 | q_420556897d22 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_42157bbc3125 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_106 | q_426baab167a3 | wrong | measure semantics | Generated measures: new_debt → engine measure / prompt |
| biz_106 | q_465a4bdab726 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_106 | q_4bc3846b6f5b | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_106 | q_4c7f65214480 | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_106 | q_548fbb9fc9e1 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_54ee9f17dc31 | abstain | period | Generated measures: revenue → prompt / NLU |
| biz_106 | q_56724d89c623 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_59ababa26d62 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_5e0db0c65c8f | wrong | LLM spec | Generated measures: payment_method_revenue → prompt |
| biz_106 | q_5ec9e9d3a54d | abstain | entity | Unanswerable: Thiếu chiều category → profiler / canon builder |
| biz_106 | q_6142648cb6c8 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_106 | q_6b97346f858f | abstain | LLM spec | Question timeout (20s) → prompt |
| biz_106 | q_784bf8f76796 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_81cc91f86744 | wrong | parse | Generated measures: gross_profit → canon builder / profiler |
| biz_106 | q_81d6b5a181f4 | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_106 | q_831658029945 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_83878331afed | abstain | entity | Unanswerable: Thiếu chiều category → profiler / canon builder |
| biz_106 | q_87fe5ac2d2b1 | abstain | measure semantics | Abstain: Kết quả không phải một số; Abstain: Bộ lọc ngày cần ngày ISO → engine measure / prompt |
| biz_106 | q_8bcc01e76de8 | abstain | LLM spec | Unanswerable: Không có tồn gốc tại ngày hỏi → prompt |
| biz_106 | q_8ff6713cd1b9 | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_106 | q_94ec5f7f1c70 | abstain | entity | Unanswerable: Thiếu chiều category → profiler / canon builder |
| biz_106 | q_97378cee7c0e | abstain | measure semantics | Generated measures: debt_outstanding_at, debt_collected → engine measure / prompt |
| biz_106 | q_97541e3502fb | wrong | measure semantics | Generated measures: debt_collected → engine measure / prompt |
| biz_106 | q_97654148d172 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_995dd5d94d45 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_9b1dce77c710 | abstain | measure semantics | Unanswerable: Số đo chưa định nghĩa: customer_name → engine measure / prompt |
| biz_106 | q_9be15002fb02 | wrong | period | Generated measures: new_debt → prompt / NLU |
| biz_106 | q_a16dfe4b7804 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_106 | q_a569fbc6b9fc | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_106 | q_a965ab7a53ee | abstain | LLM spec | Abstain: Kiểu dữ liệu không phù hợp phép so sánh → prompt |
| biz_106 | q_b403f2ea71e5 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_b5c0715af111 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_106 | q_bfa382e47ca0 | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_106 | q_ca29c57994d9 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_caaa78ea3c1b | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_cc989ac5d7a0 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_106 | q_d7dbc4edf96e | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_106 | q_dac20ca9084f | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_106 | q_e0eb2f43ba7b | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_e61ebdabf51c | abstain | LLM spec | Question timeout (20s) → prompt |
| biz_106 | q_e9f855ca763f | abstain | LLM spec | Unanswerable: Không có tồn gốc tại ngày hỏi → prompt |
| biz_106 | q_f0f5f32cf295 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_f76e9f531b6c | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_106 | q_f91bb056b0b6 | abstain | LLM spec | Abstain: Kiểu dữ liệu không phù hợp phép so sánh → prompt |
| biz_116 | q_040c9dd7f4de | abstain | base quantity | Unanswerable: Không có đối tượng phù hợp → profiler / canon builder |
| biz_116 | q_06fad2e085de | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_0cad040011d1 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_0dca3f5299ba | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_0edf28a79c0c | wrong | base quantity | Generated measures: qty_sold_base → profiler / canon builder |
| biz_116 | q_0f8a62e75088 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_0fe7c0c36f42 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_1295f18bd2fe | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_1ab03eb1b95b | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_1b118bb533ea | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_1fafcda3bc1d | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_23e155632945 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_270c4da7ec27 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_27eebcccdf1f | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_287292f3f5e1 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_28eade307fbe | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_3179080f2520 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_31c024e7b485 | abstain | LLM spec | Generated measures: customer_group_revenue → prompt |
| biz_116 | q_33d62334679f | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_35c0ef009b7b | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_3765aaea5541 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_379082485c68 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn → prompt |
| biz_116 | q_3a34540528de | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_3b1947e15f4d | abstain | base quantity | Unanswerable: Không có đối tượng phù hợp → profiler / canon builder |
| biz_116 | q_4028a7af692a | wrong | unit conversion | Generated measures: qty_sold_base → value-map / canon builder / engine measure |
| biz_116 | q_42aae0334857 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_42acce5c4753 | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_48e1142db79b | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_4c6b7e495690 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_4e75fd94c469 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_51963984e8da | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_51df1d87d246 | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_544b2af36e67 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_56f805cae3a8 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn → prompt |
| biz_116 | q_58beb04d1297 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_5d38f6a80d74 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_5ec3109a5561 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_60bb26040492 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_60bba813896a | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_61cb72bdb033 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn → prompt |
| biz_116 | q_66ab3bea14e6 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_6b2ff40d8d4d | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_6d104fcb4d0f | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_6e80ad8859dc | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_717e5f91d40b | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_7b7e9b737498 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_7c2331330d42 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_7e4999ddabcf | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_84ab3fa7ec41 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn → prompt |
| biz_116 | q_87e32bb779c7 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_8aa3aaf65ac7 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_8b1ebf37838d | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_8e67014c87fb | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_9704b8976187 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_970eee3ef32f | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_970f01ac7cec | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_116 | q_99fb21c2b1ee | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_9c4f266c89b7 | abstain | LLM spec | Ambiguous: Không tìm thấy thực thể chắc chắn; Abstain: Thiếu khả năng chưa chứng minh thiếu nguồn: lines.unit_price → prompt |
| biz_116 | q_9ca8c9bcd510 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_9da820e20d62 | wrong | unit conversion | Generated measures: qty_sold_base → value-map / canon builder / engine measure |
| biz_116 | q_a1cef213d069 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_a261fd5dd101 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_a62c4bac18ba | abstain | base quantity | Unanswerable: Không có đối tượng phù hợp → profiler / canon builder |
| biz_116 | q_a6c7de39ae5e | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_a7d7f67cdf23 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_ab189f9bec71 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_ab6f568c8295 | abstain | LLM spec | Abstain: Kết quả không phải một số → prompt |
| biz_116 | q_af9d9cd7be87 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_afe257db30d1 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_bafa5c2589c4 | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_bd6fee4b2a4f | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_bd7f91b76149 | abstain | base quantity | Unanswerable: Không có đối tượng phù hợp → profiler / canon builder |
| biz_116 | q_bfec45414252 | abstain | LLM spec | Abstain: Kết quả không phải một số; JSONDecodeError: Unterminated string starting at: line 1 column 483 (char 482) → prompt |
| biz_116 | q_c0bce6d2640a | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_cdbf2bbaa37d | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_d315ef9e7e01 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_d56ec905a1e2 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_d5e26f1aba13 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_db7482372998 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_e3ffb2e7d71b | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 10792 (char 10791); JSONDecodeError: Unterminated string starting at: line 1 column 10990 (char 10989); JSONDecodeError: Unterminated string starting at: line 1 column 10996 (char 10995) → prompt |
| biz_116 | q_ee9961b2c073 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_116 | q_eebca2d30be6 | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_ef257d3c2ef4 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_f24b99ddd7c8 | wrong | base quantity | Generated measures: avg_order_value → profiler / canon builder |
| biz_116 | q_f8fbad01c2a6 | abstain | base quantity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_116 | q_fcdacd705ef0 | abstain | base quantity | JSONDecodeError: Unterminated string starting at: line 1 column 7673 (char 7672); Ambiguous: Không tìm thấy thực thể chắc chắn; JSONDecodeError: Unterminated string starting at: line 1 column 6670 (char 6669) → profiler / canon builder |
| biz_116 | q_ff3b413d7346 | wrong | base quantity | Generated measures: revenue → profiler / canon builder |
| biz_121 | q_00bb4edee433 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6834 (char 6833); JSONDecodeError: Unterminated string starting at: line 1 column 6888 (char 6887) → prompt |
| biz_121 | q_08403edda3c7 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_121 | q_0d1d7ead3e7e | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_0e46069808e0 | wrong | unit conversion | Generated measures: most_popular_item → value-map / canon builder / engine measure |
| biz_121 | q_12acf57a8170 | abstain | LLM spec | Unanswerable: Thiếu chiều customer → prompt |
| biz_121 | q_14e3b0722461 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_197487e4b9a2 | abstain | parse | Generated measures: revenue → canon builder / profiler |
| biz_121 | q_1c8ebf49a78b | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6787 (char 6786); JSONDecodeError: Unterminated string starting at: line 1 column 6939 (char 6938) → prompt |
| biz_121 | q_226862074fe9 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_22a623d3df73 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_2592e9dbbf13 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_26328d66cbe6 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_27e70e72d2dc | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_28ce28381db2 | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_121 | q_2bad0a17ac14 | abstain | entity | Ambiguous: Tên thực thể không duy nhất → profiler / canon builder |
| biz_121 | q_2d8aea0f27af | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6782 (char 6781) → prompt |
| biz_121 | q_2dc155c6526d | abstain | period | Unanswerable: Thiếu bảng price_history → prompt / NLU |
| biz_121 | q_302e0a7d6e89 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_3b6fe798cd47 | wrong | period | Generated measures: qty_sold_base → prompt / NLU |
| biz_121 | q_3fc34d6baada | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_4697998a9e2d | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6839 (char 6838); JSONDecodeError: Unterminated string starting at: line 1 column 6786 (char 6785) → prompt |
| biz_121 | q_46a6577343f1 | abstain | parse | Generated measures: revenue → canon builder / profiler |
| biz_121 | q_4a21596d5124 | abstain | period | Unanswerable: Thiếu bảng price_history → prompt / NLU |
| biz_121 | q_4ac933ecda53 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_4bdb1a8972ce | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_121 | q_4d62702edd62 | wrong | unit conversion | Generated measures: most_popular_item → value-map / canon builder / engine measure |
| biz_121 | q_57cf71f4503a | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_5c5ff524d0d9 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_5db586652e91 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_63fc164a2376 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_6501ddf05b36 | abstain | LLM spec | Abstain: Kiểu dữ liệu không phù hợp phép so sánh; Abstain: Cần kiểu danh sách hoặc bảng cho nhiều nhóm → prompt |
| biz_121 | q_6e3896c1d2db | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6615 (char 6614); JSONDecodeError: Unterminated string starting at: line 1 column 6592 (char 6591); JSONDecodeError: Unterminated string starting at: line 1 column 6327 (char 6326) → prompt |
| biz_121 | q_788ba58564e4 | abstain | LLM spec | Abstain: Bộ lọc ngày cần ngày ISO → prompt |
| biz_121 | q_7b81f86b8409 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_83ddbda300ed | abstain | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_998a15f3e0f0 | wrong | unit conversion | Generated measures: price_on → value-map / canon builder / engine measure |
| biz_121 | q_9ad226a1d120 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_121 | q_9c81a130f93c | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_a2dca8d2acc3 | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_121 | q_a40aa0aa5714 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_a812b5173a24 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_a8441d838909 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 7454 (char 7453); JSONDecodeError: Unterminated string starting at: line 1 column 7301 (char 7300); JSONDecodeError: Unterminated string starting at: line 1 column 7485 (char 7484); ValueError: Membership filter requires scalar values → prompt |
| biz_121 | q_ac502a99776e | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_121 | q_afbd14ac29de | abstain | measure semantics | Unanswerable: Thiếu chiều line_amount → engine measure / prompt |
| biz_121 | q_b1ded3f92782 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_b6d86f76cfc9 | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6840 (char 6839); JSONDecodeError: Unterminated string starting at: line 1 column 6787 (char 6786) → prompt |
| biz_121 | q_c310ea22d66d | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_121 | q_caee0d8a8de3 | wrong | unit conversion | Generated measures: most_popular_item → value-map / canon builder / engine measure |
| biz_121 | q_cd78ecfafd5e | abstain | period | Unanswerable: Thiếu bảng price_history → prompt / NLU |
| biz_121 | q_d93c57f6fc7a | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_d9f6efd2a92c | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_121 | q_da501a232d0c | abstain | LLM spec | JSONDecodeError: Unterminated string starting at: line 1 column 6775 (char 6774); JSONDecodeError: Unterminated string starting at: line 1 column 6882 (char 6881) → prompt |
| biz_121 | q_da830fdc690c | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_121 | q_de25efb21b9a | abstain | LLM spec | Question timeout (20s) → prompt |
| biz_121 | q_de90d8e4c393 | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_121 | q_e3047e65e537 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_121 | q_e308f9743d56 | abstain | LLM spec | Generated measures: returned_order_count → prompt |
| biz_121 | q_ec33e9c57c6e | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_121 | q_f26d33760e59 | abstain | period | Unanswerable: Thiếu bảng price_history → prompt / NLU |
| biz_121 | q_ffcb6868973c | abstain | period | Unanswerable: Thiếu bảng price_history → prompt / NLU |
| biz_123 | q_08c12a0fd506 | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_123 | q_09ac426d8fa6 | abstain | LLM spec | Unanswerable: Cần tên bảng other_*; KeyError: 'table' → prompt |
| biz_123 | q_0a76d3680594 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_0bf0638eaa4d | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_123 | q_0ed6031586cc | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_123 | q_11d72b8e4f6a | wrong | period | Generated measures: new_debt → prompt / NLU |
| biz_123 | q_12bcf28ac9f0 | abstain | entity | Ambiguous: Không tìm thấy thực thể chắc chắn → profiler / canon builder |
| biz_123 | q_18e8c7f00fce | wrong | LLM spec | Generated measures: debt_outstanding_at → prompt |
| biz_123 | q_228efd786818 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_229f2e23c3c6 | wrong | LLM spec | Generated measures: qty_sold_base → prompt |
| biz_123 | q_250cf7d222c0 | abstain | LLM spec | Unanswerable: Cần tên bảng other_* → prompt |
| biz_123 | q_252acdcf54fb | abstain | LLM spec | Unanswerable: Thiếu chiều nhóm → prompt |
| biz_123 | q_2a79a2115ada | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_123 | q_2d2d91435d5d | abstain | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_2ea34572153a | abstain | LLM spec | Generated measures: customer_group_revenue → prompt |
| biz_123 | q_334438589ac0 | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_123 | q_33f75059825a | abstain | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_353b11adef47 | abstain | LLM spec | Generated measures: price_on, avg_order_value → prompt |
| biz_123 | q_3d6b67299c1d | abstain | period | Generated measures: new_debt → prompt / NLU |
| biz_123 | q_3db974fe3641 | abstain | measure semantics | Unanswerable: Số đo chưa định nghĩa: customer_name → engine measure / prompt |
| biz_123 | q_3fe3f0931b71 | abstain | period | Unanswerable: Cần một lần tăng giá xác định → prompt / NLU |
| biz_123 | q_42f55486f412 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_123 | q_43bd6fa219e8 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_498456d33c36 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_4a7753540dbd | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_123 | q_5a06c0d6b43f | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_123 | q_688299e017d0 | abstain | LLM spec | Unanswerable: Thiếu bảng tồn kho → prompt |
| biz_123 | q_7b7d5819e674 | wrong | LLM spec | Generated measures: avg_order_value → prompt |
| biz_123 | q_88e1971e99bf | abstain | LLM spec | Abstain: LLM unanswerable chưa được kiểm chứng → prompt |
| biz_123 | q_8efba6cd610e | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_916407612bf4 | wrong | LLM spec | Generated measures: new_debt → prompt |
| biz_123 | q_93d4030bafe4 | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_123 | q_9682c347c2e1 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_97b3f5b2c64e | abstain | LLM spec | Generated measures: price_on, avg_order_value → prompt |
| biz_123 | q_985f9fd07819 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_9a288f7ce6e4 | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_123 | q_9ffe32ff8c39 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_a357aa1e8b54 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_a634c6db12d4 | wrong | measure semantics | Generated measures: debt_outstanding_at → engine measure / prompt |
| biz_123 | q_a666a74dcbea | abstain | LLM spec | ValueError: Membership filter requires scalar values; Abstain: compare_to requires a comparison operation → prompt |
| biz_123 | q_a72c4fccfdbd | abstain | LLM spec | Unanswerable: Thiếu bảng tồn kho → prompt |
| biz_123 | q_b1feb7411099 | wrong | LLM spec | Generated measures: order_count → prompt |
| biz_123 | q_b2d6d7e451ac | abstain | LLM spec | ValueError: Membership filter requires scalar values → prompt |
| biz_123 | q_b2f158b6c3f9 | wrong | LLM spec | Generated measures: ingredient_revenue → prompt |
| biz_123 | q_b3104dec243e | wrong | period | Generated measures: revenue → prompt / NLU |
| biz_123 | q_c0c508d7fdfd | abstain | LLM spec | Unanswerable: Thiếu chiều nhóm → prompt |
| biz_123 | q_cf239556b57d | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |
| biz_123 | q_e07c3a1669e0 | abstain | measure semantics | Unanswerable: Thiếu bảng tồn kho → engine measure / prompt |
| biz_123 | q_eeb3077183e1 | wrong | LLM spec | Generated measures: revenue → prompt |
| biz_123 | q_f0ba4122749b | wrong | parse | Generated measures: debt_outstanding_at → canon builder / profiler |

## Generic remedy by cause

- **parse** (canon builder / profiler): Mixed grouped money and decimal cells; missing mapped order clock; or non-order table discarded by order-only fill-down. Inspect retained rows, not export furniture.
- **base quantity** (profiler / canon builder): Itemized order export demotes qty/name/price to extras and collapses goods_total. Promote only explicit item headers and preserve item granularity.
- **unit conversion** (value-map / canon builder / engine measure): Check large/base orientation, name/code/category keys, resolved chain factor, and sold-unit versus base-unit filter. Use base-unit remainder for large packaging.
- **entity** (profiler / canon builder): Missing or duplicate catalog identity/attributes; keep the populated product code when the competing barcode column is empty, or select the unique declared key with strictly better sales-reference coverage; restore skipped catalogs. Preserve genuine ambiguity.
- **period** (prompt / NLU): Generated date window, weekday, comparison family or inclusive endpoint disagrees with the question. Teach rulebook periods; regenerate malformed plans.
- **measure semantics** (engine measure / prompt): Debt snapshot versus historical balance, customer-count versus money, returned-order debt eligibility, missing canonical lot/stock view, or post-aggregation threshold/output format. Require semantic measure and aggregation matching the question.
- **LLM spec** (prompt): Wrong/missing measure, incompatible output/group/filter, unsupported capability, or truncated/malformed generated JSON. Regenerate compact typed plans; do not infer missing information as zero.
