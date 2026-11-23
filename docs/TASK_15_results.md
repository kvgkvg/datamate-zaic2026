# TASK 15 results

Train labels were used for the proxy audit and calibration. No submission_gold.jsonl was read and no public evaluation was run. Replays reused round-4 specs byte-for-byte, with no generation or model downloads. Shop rebuilds and execution ran sequentially, workers=1.

## Proxy root causes

| Shop | Baseline wrong + abstain | Root cause / evidence | Primary cause counts |
|---|---:|---|---|
| biz_116 | 87 | Itemized sales were classified as orders: qty/base-qty/name/price became extras and line amounts were lost. Catalog fill-down discarded the master. Cached cement factors reversed explicit README equations. | base quantity: 69; LLM spec: 15; unit conversion: 2; period: 1 |
| biz_105 | 74 | Grouped money columns misparsed decimal cells; order clock/customer were extras. Order-only fill-down discarded purchase/conversion tables. Some plans confuse drink size with units or omit size filters. | LLM spec: 26; parse: 35; period: 5; measure semantics: 5; unit conversion: 3 |
| biz_106 | 64 | A partially populated barcode displaced the SKU referenced by sales lines, creating duplicate product identities and entity failures. Purchases were discarded. Remaining debt, size, date and output plans have semantic errors. | entity: 17; LLM spec: 20; parse: 6; measure semantics: 16; period: 5 |
| biz_121 | 60 | Base/large conversion columns were reversed, corrupting packaging chains and ranking. RX/purchase-detail tables were discarded. Remaining errors include missing lot/stock views and malformed RX/window/aggregation plans. | LLM spec: 21; entity: 12; unit conversion: 4; measure semantics: 12; parse: 2; period: 9 |
| biz_123 | 50 | Order-only fill-down discarded lot, purchase and stock-ledger tables. Remaining debt plans confuse customer counts, historical balances, age filters, returned-order eligibility and multi-value outputs. | parse: 5; LLM spec: 29; measure semantics: 11; period: 4; entity: 1 |

All 335 baseline errors/abstentions are individually classified in [the proxy audit](TASK_15_proxy_audit.md); full questions, predictions, train references, errors and generic remedies are in `artifacts/task15/proxy_audit.json`. Causes are primary hypotheses, not a claim that every wrong plan becomes correct after a data fix.

## Generic fixes

- Repair explicitly named qty/base-qty/product/price/unit columns demoted to extras, and recognize itemized order exports only when no explicit sales/detail table already exists. Recover a recorded order clock and customer column from explicit header semantics. No item names or shop IDs enter the repair code.
- Ignore order-bound fill-down rules on non-order tables instead of discarding catalogs, conversions, purchases, lots and ledgers. Resolve duplicate mapped keys when exactly one source column is populated, or a unique alternate declared key has strictly better join coverage against recorded line IDs. Preserve the displaced key.
- Correct documented large/base conversion column orientation; parse only explicit README product/unit equations and override inconsistent cached profile factors; resolve multi-level factors before saving canonical tables. Match conversions by code, name, category then explicit wildcard. Large-unit stock uses the engine resolver and keeps its remainder in base units. Never infer a factor from packaging text alone.
- Parse unambiguous decimal money cells independently of a majority thousands-grouping convention. Retain original parse counters and separately report retained-row failures after furniture exclusion. No speculative date-format change was needed.
- Add all-line and goods-only qty_base missing ratios, retained parse-failure ratio, warning count and a conservative measure dependency flag. Nested value outputs include child dependencies, including conversion-table product/unit/factor fields. Candidate type_quality uses missing-qty/parse/warning strata; type_dependency uses dependency failure. Existing candidates remain available and win ties. The dependency flag is shop-wide, not a query-row completeness proof.
- Profiler instructions now state conversion direction, itemized mapping and sales-only order continuation explicitly. Prompt changes apply on future profiling; stored question plans were not regenerated.

## Train OOF PA

**0.640000**, versus reference **0.589** (delta **+0.051000**). Exact round-4 baseline: 0.589000. Counts correct/wrong/abstain: 2249/329/422 of 3000.

Proxy baselines are recomputed from the supplied train_r4/pred_train_oof.jsonl and current train references; several differ from the prose estimates in TASK_15.md. Proxy question counts are 118 or 119, not uniformly 100.

| Proxy | Round 4 OOF PA | T15 OOF PA | Delta | T15 correct/wrong/abstain |
|---|---:|---:|---:|---|
| biz_116 | -0.119 | 0.771 | +0.890 | 93/2/23 |
| biz_105 | 0.025 | 0.050 | +0.025 | 54/48/17 |
| biz_106 | 0.227 | 0.303 | +0.076 | 66/30/23 |
| biz_121 | 0.364 | 0.424 | +0.059 | 63/13/42 |
| biz_123 | 0.356 | 0.356 | +0.000 | 69/27/22 |

Selected calibrator: **type**. LOSO candidate PA: `{"type": 0.64, "type_dependency": 0.6386666666666667, "type_provenance": 0.64, "type_provenance_entity": 0.64, "type_quality": 0.6253333333333333}`. Threshold folds exclude the target shop; choosing a model from pooled OOF retains selection optimism. Quality models are retained only when their OOF PA beats existing candidates.

## Public label-free statistics

Coverage is not accuracy: **714 answered / 286 abstained**. Per-shop sample counts and quality features are in `artifacts/task15/public_stats.json`.

| Shop | Answered | Abstain | Sample answers | Goods qty missing | Warnings |
|---|---:|---:|---:|---:|---:|
| dev_001 | 65 | 22 | 352/435 | 0.000 | 0 |
| dev_002 | 36 | 5 | 184/205 | 0.000 | 0 |
| dev_003 | 96 | 33 | 550/645 | 0.000 | 2 |
| dev_004 | 67 | 29 | 352/480 | 0.000 | 0 |
| dev_005 | 66 | 21 | 355/435 | 0.000 | 31 |
| dev_006 | 80 | 31 | 417/555 | 0.000 | 6 |
| dev_007 | 48 | 12 | 258/300 | 0.000 | 0 |
| dev_008 | 61 | 38 | 333/495 | 0.000 | 0 |
| dev_009 | 21 | 0 | 105/105 | 0.000 | 0 |
| dev_010 | 57 | 2 | 290/295 | 0.000 | 0 |
| dev_011 | 26 | 14 | 137/200 | 0.000 | 0 |
| dev_012 | 22 | 28 | 130/250 | 0.000 | 0 |
| dev_013 | 36 | 21 | 201/285 | 0.000 | 0 |
| dev_014 | 33 | 30 | 220/315 | 0.000 | 0 |

## Diagnostics before and after

[Public diagnostic appendix](TASK_15_public_diagnostics.md) lists all 15/14/68 baseline source-field failures and their raw examples. They are note/total/repeated-header rows, not evidence of broken Excel serial or money date parsing. dev_012 quantities are unrecorded service data; dev_013 missing quantities belong to non-goods rows. dev_004 has inverted base/large conversion mappings despite clean parse counts.

| Shop | Qty missing before → after | Missing line amounts before → after | Raw failing fields before → after | Retained failing cells after | Warnings before → after |
|---|---|---|---|---:|---|
| biz_116 | 39889/39889 → 0/39889 | 32602 → 0 | 0 → 0 | 0 | 1 → 0 |
| biz_105 | 17/138000 → 17/138000 | 0 → 0 | 0 → 0 | 0 | 3 → 0 |
| biz_106 | 0/126186 → 0/126186 | 0 → 0 | 0 → 0 | 0 | 1 → 0 |
| biz_121 | 0/82920 → 0/82920 | 0 → 0 | 0 → 0 | 0 | 33 → 1 |
| biz_123 | 0/62941 → 0/62941 | 0 → 0 | 0 → 0 | 0 | 6 → 5 |
| dev_001 | 0/90297 → 0/90297 | 0 → 0 | 0 → 0 | 0 | 0 → 0 |
| dev_002 | 0/84146 → 0/84146 | 0 → 0 | 68 → 68 | 0 | 2 → 0 |
| dev_003 | 0/100210 → 0/100210 | 0 → 0 | 0 → 0 | 0 | 4 → 2 |
| dev_004 | 0/32869 → 0/32869 | 0 → 0 | 0 → 0 | 0 | 0 → 0 |
| dev_005 | 0/75970 → 0/75970 | 0 → 0 | 0 → 0 | 0 | 32 → 31 |
| dev_006 | unavailable → unavailable | None → None | 0 → 0 | 0 | 6 → 6 |
| dev_007 | 0/119070 → 0/119070 | 0 → 0 | 0 → 0 | 0 | 1 → 0 |
| dev_008 | 0/151392 → 0/151392 | 0 → 0 | 0 → 0 | 0 | 1 → 0 |
| dev_009 | 22490/22490 → 22490/22490 | 0 → 0 | 0 → 0 | 0 | 0 → 0 |
| dev_010 | 0/43935 → 0/43935 | 0 → 0 | 6 → 6 | 0 | 0 → 0 |
| dev_011 | 0/6043 → 0/6043 | 0 → 0 | 0 → 0 | 0 | 1 → 0 |
| dev_012 | 6060/6060 → 6060/6060 | 0 → 0 | 14 → 14 | 0 | 0 → 0 |
| dev_013 | 11344/31987 → 11344/31987 | 0 → 0 | 0 → 0 | 0 | 1 → 0 |
| dev_014 | 15/10122 → 0/10107 | 0 → 0 | 15 → 15 | 0 | 2 → 0 |

Final integrity receipt: `artifacts/task15/verification.json` (15,000/5,000 complete unique sample IDs, byte-identical source specs, matching code hashes and no unexplained line-count growth). Full all-shop before/after: `artifacts/task15/diagnostics.json`. Raw failures remain visible; retained failures measure the cells that survive export-row exclusion.

## Reproduction, limits and cloud rebuilds

Run `.venv/bin/python -m scripts.task15_rebuild`, then `bash scripts/task15_replay.sh`. `before.json` must be preserved from the original canonical snapshots. Rebuild records include a canon source hash; resuming rebuilds repeats only records from older code. A final ten-shop refinement corrected unit-column description ambiguity and recognized aggregate labels lost during date parsing. A final product-key check rebuilt and replayed biz_106 only: sales reference SKU rather than the partially populated barcode; unchanged-shop answer hashes were verified. A final source-role guard restored dev_001 to one detail table rather than duplicating its rows as a second sales table; only that public shop was rebuilt/replayed, with all other answers verified unchanged. Execution timing below includes the targeted replays. Untouched snapshots retain their build hashes and per-change compatibility proofs: identical repaired profiles for the sales guard; no competing declared product IDs for the key repair; and, for the initial unit/raw-label refinement, identical profiles plus zero canonical raw parse failures. Original round-4 run artifacts are unchanged. Replay provenance includes specs and source SHA-256 hashes.

Shops above 300k raw rows were not rebuilt locally: **biz_124 (305,973)**, **dev_006 (302,800)**. Their replay uses the existing canonical snapshot; rebuild those in cloud and repeat both calibration and the public replay before treating these results as a fully rebuilt run.

Estimates: implementation/audit/tests 60–90 minutes; local rebuild batch 20–30 minutes, subsequently revised by 20 minutes for frozen-source rebuilds and six minutes for the final refinement; train replay 25–40 minutes; public replay 10–20 minutes. Jobs were checked at their announced estimates, with revised estimates stated when needed. The targeted product-key pass was estimated at eight minutes, then revised by five minutes at its scheduled check; the public sales-role guard was estimated at five minutes. The first replay was explicitly interrupted after rebuilt diagnostics exposed the conversion-description ambiguity; its artifacts are quarantined under `artifacts/task15/aborted_replay`. The final replay starts from fresh output directories after the ten-shop refinement. A final monotone feature refresh adds conversion-table dependencies to every stored sample, asserts answer hashes are unchanged, then repeats train vote/LOSO calibration and public vote. Original execution source hashes and the feature-refresh proof are preserved under artifacts/task15/.

Measured replay execution: train 40.08 min; public 12.10 min. Tests: **218 passed**. Command: `.venv/bin/python -m unittest discover -s tests`; log: `artifacts/task15/tests.log`.

Remaining defects include generated purchase questions using sales measures, omitted size/RX filters, multi-value formats, fabricated comparison windows, debt/customer-count semantics, and unverified LLM unanswerability. Those are recorded in the per-question audit; no train-answer patches or public tuning were introduced.

Delivery bundle: `artifacts/task15/task15.bundle`, based on bdaca68. Runtime artifacts remain under ignored paths; code, tests, scripts and the three report documents are included in the bundle. `artifacts/task15/commit.txt` records its commit.
