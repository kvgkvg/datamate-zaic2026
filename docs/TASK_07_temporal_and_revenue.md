# TASK 07 — Teencode normalization, Vietnamese temporal tagger, revenue engine bugs

Evidence (round-0 specs replayed with TASK 06 engine; artifacts/debug/revenue.jsonl):
LLM period errors dominate simple questions: "hqua" -> quarter Q4/2025; "bữa qua" -> 2025-02-01..
2025-04-10; "tháng 12/2025" -> month 2 without year; "tháng 1 năm 2025" -> month 2; compare
questions without compare_op; category ("nhóm chiên xào") / product ("gas petrolimex 12kg")
filters dropped. Engine errors: period kind `date_range` with start=end returns unanswerable
(e.g. "hôm qua ... " correctly mapped to a 1-day range); `day` revenue off by ~2%
(biz q "dthu bữa nay" as_of 2025-06-22: engine 24,101,000 vs train 23,513,000; "hnay ..." as_of
2025-11-05: 27,629,500 vs 27,145,500; "Tuần trước riêng ca chiều": 14,082,900 vs 16,144,700).

## 1. `nlu/normalize.py` — Vietnamese chat normalization (generic language resource)
Lowercase, NFC, collapse spaces; a lexicon of common Vietnamese chat abbreviations / teencode,
applied on accent-insensitive token matching, producing an accented canonical text, e.g.
hqua/hqa/bữa qua/bua qua→hôm qua; hnay/bữa nay/bua nay→hôm nay; bn/bnhiu/bnhieu/bao nhiu/
nhiu→bao nhiêu; dthu/dt→doanh thu; đh/dh→đơn hàng; th/thg→tháng; z/v (sentence-final)→vậy;
ko/k/hok→không; đc/dc/đk→được; sp→sản phẩm; kh→khách hàng; nv→nhân viên; ncc→nhà cung cấp;
tr/trieu→triệu; k (after number)→nghìn; vs→với/so với; ... Keep it a general list (~80 entries)
of chat Vietnamese, NOT derived from specific train answers. Also restore diacritics for key
domain words when written without accents (thang→tháng, tuan→tuần, quy→quý, nam→năm, ngay→
ngày, doanh thu, don, khach, huy, tra hang...) via accent-insensitive dictionary lookup.

## 2. `nlu/temporal.py` — rule-based temporal tagger (HeidelTime/SUTime style)
Input: normalized text + as_of. Output: list of matches `{span, PeriodSpec, confidence, role}`
where role ∈ {main, compare, cutoff}. Cover rulebook §2 expressions: hôm nay, hôm qua, hôm kia,
ngày D/M(/Y), ngày D tháng M (năm Y), tuần này, tuần trước/tuần rồi, tháng này, tháng trước/
tháng rồi, tháng M(/Y) (no year → this year unless after today → last year), quý Q(/Y), năm Y,
năm nay, năm ngoái, từ đầu năm (tới nay), từ đầu tháng (đến nay), N ngày/tuần/tháng gần nhất/
qua, từ X đến Y, đến hết ngày X / tính đến hôm nay (cutoff), Tết (năm Y), trước Tết, ca sáng/ca
chiều, thứ X (weekday), giờ. Compare cues: "so với tháng trước/kỳ trước/cùng kỳ năm trước/tuần
trước/hôm qua" → compare PeriodSpec. Unit-test every pattern incl. no-diacritic forms.

## 3. Integration (pipeline/prompt.py + pipeline/run.py)
- The question shown to the LLM = original + normalized text.
- Tagger output appears in the prompt as "Kỳ nhận diện: ..." (resolved dates).
- After the LLM spec: if the tagger produced exactly one `main` match with confidence ≥ 0.9,
  override spec.period with it (log override counts); same for compare period when a compare
  cue is present and the spec has compare_op. If the LLM gave a percent output with a compare
  cue but no compare_op → set pct_change/diff per cue words ("bao nhiêu %"/"mấy phần trăm" →
  pct_change; "chênh/hơn/kém bao nhiêu" → diff).
- Entity mentions: if the spec has no product/category filter but fuzzy entity resolution
  finds a strong product/category/customer/staff mention in the normalized question
  (rapidfuzz partial_ratio ≥ 90 on accent-stripped names, longest match wins), add it as a
  filter (log counts). Ambiguous → abstain.

## 4. Engine bugs
- `date_range` with start == end (and any 1-day range) must behave like `day`; find why it
  returns unanswerable (coverage check?).
- Day/week revenue small mismatches: investigate with local canon for the examples above
  (as_of filtering of orders, returned/cancelled detection incl. partial returns, duplicate
  identical lines within an order counted once (§8), shift by order time). Fix generically.

## 5. Measure
Replay with engine_debug on the round-0 specs (period overrides applied in replay too) and
report before/after per measure & answer type. Also report tagger coverage: % of train
questions with a main temporal match, and agreement of tagger vs LLM period.
HARD RULES as before. Commit locally (bundle w/ named branch if .git read-only). No push.
