# TASK 17 — Train error taxonomy → one generic fix

## Context
Best: train_r4x10 OOF 0.667 (≈271 wrong, ≈456 abstained), public 0.192 (r4_t15).
TASK 16/16c (README conventions) gave no gain → stopped; gates kept as a safety layer.

## Work
1. Error taxonomy on artifacts/runs/train_r4x10 (train labels only). For every wrong
   or abstained question, assign ONE root cause, decided mechanically where possible:
   - spec_wrong: the LLM QuerySpec picks the wrong measure, filter, period or grouping
     (the engine is correct for that spec);
   - engine_gap: the needed operation can't be expressed or is unsupported;
   - entity_resolution: the wrong product, customer or staff entity is matched;
   - answer_format: the value is right but its type, list, table, rounding or units are wrong;
   - canon_data: canon parquet is wrong or missing columns/rows;
   - calibration_abstain: a correct majority answer gets abstained by calibration;
   - vote_split: the right answer is in the samples but not the majority.
   Report counts and PA impact per cause, per answer type and per shop. Include 5 examples per cause.
2. Pick the cause with the largest recoverable PA that has a GENERIC fix: no shop IDs,
   no value rules tuned to the questions. Implement it with tests.
3. Measure it on train with leave-one-shop-out (OOF PA). If it needs LLM regeneration,
   prepare the cloud script only (no local models) and report its ETA; Claude launches it.
   If it's engine, format or calibration only, replay locally from cached samples,
   one shop at a time.
4. Write docs/TASK_17_results.md with the taxonomy table, the chosen fix, OOF before
   and after, and per-shop deltas. Commit and push to main.

## Rules
- Never read submission_gold.jsonl. Don't touch public labels.
- Generic only: no hardcoded shops or values.
- Local work one shop at a time (14GB RAM). No local model downloads or inference.
- No periodic polling; give an ETA.
