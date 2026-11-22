# TASK 10: canonical money scale and join safety

Audit every canonical train/dev shop sequentially using inputs only. Record line/order join cardinalities, arithmetic agreement, repeated order totals, money magnitudes and fractional shares, and per-order revenue quantiles. Save before/after reports and flag suspicious scale or multiplicity.

Repair at generic ownership boundaries: column-level money separator decisions and README unit cues in the builder; repeated order totals must not become line revenue; order/payment joins must preserve line cardinality. Clarify catalog intent descriptions using rulebook terminology. Add focused regression coverage.

Rebuild affected training shops sequentially, skipping raw inventories above 300,000 rows. Copy train_sc5_off to train_sc5_off_t10, replay execution with five samples/three workers, vote, recalibrate and evaluate. Gold labels are evaluation-only. No network or model downloads. Report PA against 0.2777, audit anomalies, skipped shops and local commit.

## Evidence and implementation

The 44-shop input-only baseline audit found no engine join multiplication. The sales engine does not join payment rows: payments remain per-order histories for date-sensitive debt calculations. The audit records a hypothetical unsafe raw payment join separately. Header duplicates are normalized at engine load, and the vector product grouping merge validates many-to-one cardinality.

The reported biz_129 scale error came from compact money strings: `1,45tr` was interpreted as 145 million. Explicit compact-unit coefficients now use decimal punctuation. The biz_112 profile specified decimal-comma for source values such as `45,000.0000`; a majority decision across the source money column now overrides that hint. Ambiguous three-digit groups use one convention for the whole column. README money-unit cues affect only monetary fields, and explicit k/tr units retain their own units.

Repeated line amounts require a matching order total and a repeated pattern within the source column before repair; rare equal-priced or discounted items do not establish a mapping error. Derive item amounts from quantity, unit price and line discount; retain payable totals (which may include shipping/discounts), and derive missing goods totals from item arithmetic. Equal legitimate lines remain unchanged.

`scale_rebuild.py` selects shops from audit flags, processes one at a time, resumes completed shops, and reports inventories above 300,000 total raw rows. All 14 flagged train/dev shops were rebuilt; biz_124 (305,973) and dev_006 (302,800) were skipped for cloud rebuilding. Six additional train shops were rebuilt during initial investigation. No new build warnings appeared relative to the baseline audit.

Replay uses the original five stored generated specs on `artifacts/runs/train_sc5_off_t10`. Existing execution/vote outputs were removed in the copy before replay. Catalog wording changes apply to subsequent generation; this experiment isolates execution on repaired inputs. The original run directory is preserved. Calibration/evaluation use gold references only at the requested scoring stage.

Verification: 123 focused canonical, engine, temporal, prompt, and pipeline tests passed (`PYTHONPATH=.:tests .venv/bin/python -m unittest tests.test_scale tests.test_canon tests.test_canon_sales tests.test_canon_build_blockers tests.test_engine_measures tests.test_engine_period tests.test_engine_query tests.test_temporal_revenue tests.test_prompt tests.test_pipeline`). Detailed audit measurements, build status and replay logs are under `artifacts/task10/`.
