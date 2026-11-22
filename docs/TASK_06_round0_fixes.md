# TASK 06 — Fixes from train round 0 (PA −0.265: 238 correct / 1033 wrong / 1729 abstain)

Local inputs now available (light, safe for 14 GB RAM if you load ONE shop at a time):
- `artifacts/canon/biz_*` — canonical parquet tables for all 30 train shops (pyarrow installed).
- `artifacts/runs/train_round0b/{specs,exec,pred_train}.jsonl` — 3000 specs from Qwen3-14B (1 sample).
- Train answers `../train/answers.jsonl` (dev set; allowed for debugging/eval, never in solver code).

## Findings (Claude's analysis)
1. 1557/3000 specs invalid -> abstain. Root cause (verified on vLLM): with optional properties
   in the structured-output schema the model simply OMITS fields, e.g.
   `{"kind":"month","year":2026}` without `month`. Making every property `required` (nullable
   allowed) made it emit `month: 6`. => Transform the QuerySpec JSON schema recursively: every
   object lists all its properties as required, optional ones as `anyOf [T, null]`; keep enums.
   Also add a deterministic post-repair before validation (e.g. kind=month with date "YYYY-MM"
   -> month/year; drop unknown keys) and log repair counts.
2. Engine says "Thiếu orders.order_date" for shops whose canon has order dates (example
   q_028dcfb561ea, customer share question). Find why the engine doesn't see the field
   (column naming / loader / view) and fix generically.
3. LLM over-uses `unanswerable`: 417 specs, only 43 correct, 347 wrong (e.g. pharmacy category
   "tiêu hóa" exists in the drug list but the model says no category). Fixes:
   (a) LLM-unanswerable is a vote that is honoured only if the engine's capability check also
       fails or calibration says so; otherwise abstain (never a confident unanswerable from the
       LLM alone);
   (b) the shop summary must expose categories/groups that live in other tables (e.g. drug group
       in the drug catalogue) — canon: map them to products.category generically when a
       product-attribute table has a group column; summary lists them.
4. Growth / compare questions answered as absolute values (spec measure=revenue, no
   compare_op, output percent). Fixes: prompt rules with a few GENERIC hand-written patterns
   derived from the rulebook (not from train answers): "tăng/giảm bao nhiêu %" -> compare_op
   pct_change + compare_period = previous; "chênh lệch/hơn kém bao nhiêu" -> diff; "chiếm bao
   nhiêu %" -> share_of_total; plus a consistency repair: output percent + no compare_op +
   non-percent measure -> invalid (abstain) rather than wrong.
5. Measures at 0% on train in round 0 — debug the ENGINE with the local canon + specs:
   price_on 0/61, stock_at_end 0/32, other_tables 0/25, cancel_rate 0/15, avg_order_value 6/54,
   qty_sold_base 1/44, distinct_customers 0/13, unsold_items, price_increase_effect,
   most_popular_item, all `percent`, `date`, `list`, `string`, `table` answer types 0 correct
   (formatter / result-shape bugs likely). Revenue 87 correct / 314 wrong: check whether wrong
   ones are spec errors (period/filter) or engine errors (eligibility, returns, as_of cut-off).
6. Exec hung on biz_106 (pool worker died / infinite loop): per-question timeout (20 s) with
   process isolation; a timeout = abstain; never block the run.

## Deliverable: `scripts/engine_debug.py`
`--run artifacts/runs/train_round0b --shops biz_101,...` re-executes stored specs locally (one
shop at a time), scores against train answers, prints per-measure and per-answer-type
correct/wrong/abstain, and dumps wrong cases (question, spec, engine value, gold) to
`artifacts/debug/<measure>.jsonl`. Use it to fix the engine until the obvious systematic bugs
are gone. Do NOT special-case questions; every fix must be a rulebook-generic behaviour.
Report before/after table (per measure, per answer type) on all 30 train shops from the SAME
round-0 specs, so we can separate engine gains from LLM gains.

HARD RULES: no shop ids or question text in code; gold public file never read.
Commit locally (bundle with named branch if .git read-only). No push.
