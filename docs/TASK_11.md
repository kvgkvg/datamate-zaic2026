# TASK 11 plan

Use public execution artifacts and raw/canonical inputs only for diagnosis. Never read public gold or public evaluation outputs; train labels are reserved for final evaluation.

1. Record order rows and date coverage for all 44 canonical shops; trace missing dates through profiles, raw tables, builder and engine. Add generic date propagation and engine fallbacks with regression tests.
2. Inspect unresolved public mentions and shop catalog candidates. Improve generic normalization, containment, token/abbreviation matching and product/category preference while preserving genuine ambiguity and explicit-code precedence.
3. Rebuild only affected shops sequentially, skipping raw inventories above 300,000 rows. Record before/after coverage for all shops.
4. Copy public_r1/train_r1, replay five stored samples with four workers, vote, calibrate the train copy and evaluate train only. Report public label-free per-shop outcomes and train PA.
5. Run existing tests, document evidence/results, and commit locally or create a named-branch bundle if Git metadata cannot be written. No push or model downloads.
