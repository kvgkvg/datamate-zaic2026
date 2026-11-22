# TASK 10 audit results

Inputs only: 44 train/dev shops, processed sequentially. No multiplying engine joins before or after. Payment rows remain separate per-order histories; the hypothetical raw payment join for biz_129 would produce 146,609 rows from 145,479 lines, far below the observed revenue inflation.

| Shop | Scale-mismatch lines before → after | Median unit price before → after | Remaining flags |
|---|---:|---:|---|
| biz_105 | 1 → 1 | 39000 → 39000 | SCALE_ARITHMETIC |
| biz_112 | 0 → 0 | 39 → 39000 | none |
| biz_115 | 0 → 0 | 90 → 105000 | none |
| biz_116 | 0 → 0 | not available | none |
| biz_117 | 1 → 1 | 105000 → 105000 | SCALE_ARITHMETIC |
| biz_118 | 0 → 0 | 100 → 105000 | none |
| biz_129 | 1257 → 0 | 79000 → 79000 | none |
| biz_130 | 0 → 0 | 79 → 79000 | none |
| dev_001 | 0 → 0 | 18 → 18000 | REPEATED_ORDER_TOTAL_CANDIDATE |
| dev_004 | 1329 → 0 | 110000 → 110000 | none |
| dev_007 | 107 → 0 | 79000 → 79000 | none |
| dev_011 | 16 → 16 | 150000 → 150000 | SCALE_ARITHMETIC, LINE_ARITHMETIC |
| dev_013 | 165 → 0 | 273000 → 273000 | none |
| dev_014 | 12 → 0 | 150000 → 150000 | none |

Flags are candidates for investigation, not permission to replace recorded amounts with inferred arithmetic. Constant amounts in multi-line orders, fractional money shares by column, full join cardinalities and revenue/order quantiles are retained in the JSON audits.

Skipped: biz_124 (305,973 raw rows), dev_006 (302,800 raw rows). These require cloud rebuilds. No models were downloaded; no network requests were used.

Artifacts: `artifacts/task10/audit_before.{json,md}`, `audit_after.{json,md}`, `rebuild_final.json`, `final_tests.log`, and `artifacts/runs/train_sc5_off_t10/`.


The remaining dev_001 repeated-total flag is a profile ambiguity: the same raw `Thành tiền` column is mapped into both line amount and order payable total. Equal-priced and discounted items therefore create coincident matches. The source-column pattern gate leaves these amounts unchanged. Residual scale arithmetic flags in biz_105/biz_117 (one each) and dev_011 (16) remain audit candidates, not silently overwritten source amounts.

## Replay and verification

PA: **0.277667 → 0.329667**, a gain of **0.052000** (5.2 percentage points). Correct/wrong/abstain: **1292/459/1249 → 1454/465/1081** across 3000 questions. All 15,000 stored samples replayed; 18 hit the existing 20-second execution timeout. Vote and train calibration completed on the copy. Catalog wording was not regenerated into stored specs.

| Input check | Repaired engine result |
|---|---:|
| biz_129 January 2026 revenue | 1,065,326,000 |
| biz_129 July 2026 average order value | 555,810 |
| biz_112 April 2025 revenue | 281,036,000 |

123 focused tests passed. Before/after audit JSON and Markdown, rebuild status, calibration output, and evaluation logs are in `artifacts/task10/`; copied replay outputs are in `artifacts/runs/train_sc5_off_t10/`.

Skipped for cloud rebuilding: **biz_124: 305,973 raw rows; dev_006: 302,800 raw rows**. Fourteen flagged shops were rebuilt sequentially, with no failed builds and no new warnings. Six other train shops were rebuilt during initial investigation. No network, generation, model downloads, or pushes were used.
