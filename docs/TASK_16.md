# TASK 16 — README conventions: column grain, non-goods rows, alias tables

(Spec restored after the original was lost during a local merge. The full results are in TASK_16_results.md and TASK_16b_results.md.)

## Evidence (r4_t15: OOF 0.640, public 0.192; 10-vote: OOF 0.667, public 0.189)
The public gap is four shops: dev_004, dev_013, dev_014 and dev_012, about −0.10 PA together. Their diagnostics are clean, but their READMEs state conventions that canon and the engine ignore:
- order or ticket grain repeated on each line (Khách trả, Tổng phiếu, Tiền cả phiếu);
- non-goods rows inside sales tables (Voucher / Dùng điểm / Phí ship);
- alias and nickname tables (Ghi tắt, worker nicknames);
- multi-value cells (several jobs in one cell);
- composite cells (model and plate in one cell);
- cross-ledger adjustments (trade-in already deducted);
- joins by name.

Labeled train proxies with similar phrasing: biz_102, 104, 106, 108, 109, 112, 115, 116, 118, 119, 120, 123, 128, 130.

## Work
1. Run a convention audit over all READMEs, then count proxy errors per convention class.
2. Extend the profiler with a stage F that the LLM fills in from the README, headers and samples:
   - grain;
   - row_kinds;
   - alias_tables;
   - multi_value_columns and composite_columns;
   - adjustment_links.

   Cloud runs only, no local models.
3. Make canon and the engine follow these conventions: aggregate once per declared key, exclude non-goods rows from item measures, resolve aliases, explode jobs, apply adjustments once. Add convention provenance and a `convention_dependency` calibration candidate.
4. Replay train_r4x10 and public_r4x10 with `--n 10`. Report OOF PA overall and per proxy, plus public stats without labels.

## Rules
- Generic only: no shop IDs or values hardcoded.
- Train labels only. Never read submission_gold.jsonl.
- Process one shop at a time locally.
- Check jobs at the estimated time; no periodic polling.
