# TASK 15 — Weak-shop root causes via labeled train proxies (units, base quantities, parse failures)

## Evidence (round 4: train OOF 0.589; public 0.175, scored once)
- Four public shops cost about −0.10 PA together: dev_004 −0.44, dev_014 −0.41, dev_013 −0.39, dev_012 −0.20. Without them public would be about 0.27.
- Canon diagnostics vs shop PA (label-free on the public side):
  - `qty_base_missing` ratio: dev_012 1.0, dev_013 0.35, **biz_116 1.0** (train, PA −0.12, building materials such as xi măng and gạch, the same kind of shop as dev_004, whose items are PVC pipes).
  - Fields with parse failures: dev_014 15, dev_012 14, dev_002 68 (other shops 0).
  - dev_004 has clean diagnostics but very low PA, so look for semantic or unit issues (multi-unit items sold in cây, m, bao, kg).
- Weak train shops usable as **labeled proxies**: biz_116 (−0.14 OOF), biz_105 (0.14), biz_106 (0.22), biz_121 (0.27), biz_123 (0.33).
- `derived_dependency` is False for every prediction, because no shop actually derives `line_amount` any more. The feature carries no signal.

## Work
1. **Root-cause analysis on the train proxies**, using train labels:
   - classify every wrong and abstained question of biz_116, biz_105, biz_106, biz_121 and biz_123 by cause (unit conversion, base quantity, parse, entity, period, measure semantics, LLM spec);
   - for each cause, write the generic fix: profiler/value-map, canon builder, engine measure or prompt;
   - pay attention to rulebook §10, units and conversions: base unit, multi-level packaging, "tồn theo đơn vị lớn", and qty_base when the conversion table is keyed differently, e.g. by name instead of code, or per item vs per category.
2. **Label-free checks on the public weak shops** (inputs only, no gold):
   - why qty_base is missing on dev_012 and dev_013 (conversion table not mapped? units unparsed?);
   - which 15/14/68 fields fail to parse on dev_014, dev_012 and dev_002, and why (date formats, money formats, Excel serials);
   - what dev_004's item and unit structure looks like.

   Fix only generic causes, and confirm each fix on train shops with the same pattern.
3. **Shop-level data-quality features for calibration**: the qty_base missing ratio, the parse-failure ratio, warning counts, and whether a measure the answer depends on touches a field with missing or parse-failed rows. Add them to the calibrator candidates and keep a model only if leave-one-shop-out OOF PA improves.
4. **Replay** `train_r4` → `train_r4_t15` (with `--leave-shop-out`) and `public_r4` → `public_r4_t15` with `--max-tokens 2048 --thinking off --n 5`. Rebuild changed shops one at a time; report the shops over 300k rows for a cloud rebuild. Report:
   - OOF PA, overall and for the proxy shops;
   - label-free public stats per shop;
   - diagnostics before and after.

## Rules
- Generic only, with no shop ids or values special-cased.
- Train labels are allowed. Never read `submission_gold.jsonl`, and do not run public eval.
- One shop at a time locally (14 GB RAM); no model downloads. Use `.venv/bin/python`. Tests: `.venv/bin/python -m unittest discover -s tests`.
- Write `docs/TASK_15_results.md` and commit (or bundle under `artifacts/task15/`).
