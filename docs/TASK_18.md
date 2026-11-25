# TASK 18 — Engine capability gaps from the TASK 17 taxonomy

## Context
After TASK 17: train LOSO OOF 0.674333. The taxonomy is in docs/TASK_17_taxonomy.jsonl.
- engine_gap: 176 questions (151 abstain), oracle +0.067. The dominant witness is "Collection
  measure with numeric output has no cardinality reduction", e.g. "how many products sold
  nothing in period X".
- answer_format: 13 abstains where a table column already holds the list answer
  (table_column_to_list witness).

## Work
1. Break engine_gap down into sub-capabilities and count each one. Implement the
   largest generic ones in the engine/QuerySpec:
   a. count/cardinality over a collection-valued measure;
   b. others found (e.g. boolean "is there any", percent share ops), largest first.
   Keep spec validation strict. A new operation should only apply when the LLM spec
   asks for it via the schema. Don't add keyword or phrase rules on the question text.
2. Allow projection from a table result to a list when the requested output type is list.
   This is an output adapter based on the requested type, not text matching.
3. If the LLM needs to emit a new field or op, update the NLU schema and prompt
   description. Since regeneration is required, write a cloud script (vLLM Qwen3-14B,
   /marimo/work, self-upload to release 454238327) and give its ETA. Claude launches
   it. Also report what is achievable from cached samples alone: replay locally, one
   shop at a time.
4. Run LOSO OOF on train. Write docs/TASK_18_results.md with per-shop deltas. Commit.
   If the push fails, leave a bundle.

## Rules
Same as TASK 17: never read submission_gold.jsonl; generic only; no local models;
local work one shop at a time; no polling; give an ETA at the start.
