# TASK 14 results

Stored round-3 samples were replayed without generation or model downloads. Train labels were used only for calibration, analysis and correct-exemplar selection. No released public reference file was read and no public evaluation was run. Shops executed sequentially with workers=1.

## Train OOF results

Leave-one-shop-out PA: **0.406667**, versus TASK 13 **0.584333** (rounded reference 0.584). Delta: **-0.177667**.

Selected calibrator: `type_provenance_entity`. Thresholds for each shop use the other shops; model selection uses pooled OOF PA, so selection optimism remains. Candidate OOF PA: `{"type": 0.4056666666666667, "type_provenance": 0.4056666666666667, "type_provenance_entity": 0.4066666666666667}`.

| Gold type | N | T14 correct/wrong/abstain | T14 OOF PA | T13 OOF PA | Delta |
|---|---:|---|---:|---:|---:|
| boolean | 23 | 6/7/10 | -0.043478 | 0.130435 | -0.173913 |
| date | 145 | 82/29/34 | 0.365517 | 0.668966 | -0.303448 |
| list | 193 | 9/20/164 | -0.056995 | 0.010363 | -0.067358 |
| number | 1884 | 1272/246/366 | 0.544586 | 0.641720 | -0.097134 |
| percent | 578 | 248/120/210 | 0.221453 | 0.686851 | -0.465398 |
| string | 88 | 39/5/44 | 0.386364 | 0.443182 | -0.056818 |
| table | 19 | 0/0/19 | 0.000000 | -0.578947 | +0.578947 |
| unanswerable | 70 | 0/9/61 | -0.128571 | 0.242857 | -0.371429 |

## Public label-free results

**581/1000 answered**, 419 abstentions. Samples: 3074/5000 answered. These measure coverage, not public accuracy.

Predicted types: `{"abstain": 419, "boolean": 3, "date": 26, "list": 8, "number": 406, "percent": 120, "string": 18}`.

| Shop | Answered | Abstain |
|---|---:|---:|
| dev_001 | 48 | 39 |
| dev_002 | 33 | 8 |
| dev_003 | 72 | 57 |
| dev_004 | 46 | 50 |
| dev_005 | 56 | 31 |
| dev_006 | 62 | 49 |
| dev_007 | 43 | 17 |
| dev_008 | 48 | 51 |
| dev_009 | 19 | 2 |
| dev_010 | 50 | 9 |
| dev_011 | 27 | 13 |
| dev_012 | 18 | 32 |
| dev_013 | 34 | 23 |
| dev_014 | 25 | 38 |

Full sample failure reasons and per-shop coverage: `artifacts/task14/public_stats.json`.

## Canonicalization and prompt/schema changes

- Only declared list answers honor outputs/series. Rulebook §9 requires table={columns,rows}; tables do not qualify. Scalar singleton outputs fill null/empty top-level fields, with top-level values winning; scalar multi-output arrays and series are discarded. Nested redundant scalar children canonicalize recursively. Actual nested lists and non-scalar children remain invalid. Valid unit/count selects series in conflicts, otherwise outputs wins. One-element list answers remain arrays.
- compare_to with a missing operation infers pct_change for percent or diff for number only with existing NLU comparison-family cues. Without a comparison cue, the engine retains its error. Repairs are recorded per execution and exposed as a vote feature.
- The prompt explicitly requires outputs/series=null unless the answer is a list of several values; scalar and table examples reinforce null. It requests compact one-line JSON with no whitespace outside strings. The schema places output before outputs and series. Rendering order is tested. Default max_tokens is 2048 in generation, Python entry point and CLI (the stored r3 run used 1024; previous code default was 3072). No server grammar setting was added: the permitted compact-JSON prompt route avoids assuming a particular vLLM backend/version.

Replay diagnostics: `{"public": {"answered": 3074, "json_errors": 530, "repaired": 4278, "samples": 5000, "spec_valid": 4356}, "train": {"answered": 10479, "json_errors": 1682, "repaired": 12678, "samples": 15000, "spec_valid": 12954}}`. Existing truncated responses remain truncated; prompt and token changes apply only to future generation. Full repair counts: `artifacts/task14/repairs.json`.

## Exemplar bank

`artifacts/exemplars/bank_v2.jsonl`: **2176 questions**, one canonical shape per question, retaining business_id. Construct counts (may overlap): `{"compare_to_percent": 116, "other": 2041, "outputs": 15, "series": 4}`. Sources: `{"train_r1": 1, "train_r1_t11": 12, "train_r2_t13": 2015, "train_r3_t14": 148}`.

The builder prefers correct repaired-round list outputs/series and compare_to percent specs, falls back to earlier correct runs for other questions, then uses remaining correct repaired-round specs. It rejects public runs and stale correct results whose canonicalization changes the executed spec. Correctness is determined on train executions before vote/calibration. This is a training bank, not an independent validation set; retrieval must retain leave-shop-out for train generation.

## Reproduction and verification

`bash scripts/task14_replay.sh` copies original specs byte-for-byte, records SHA-256 and source hashes, replays train with --leave-shop-out, votes and fits group OOF calibration, then replays public and applies train calibration. It rebuilds the bank and this report. Original run artifacts are untouched. No canonical shop rebuilds.

Estimated implementation/test work: 20–35 minutes; train replay: 25–35 minutes; sequential public replay: 8–15 minutes. Long jobs were checked at the announced estimates, without repeated polling.

Actual execution time: train 18.33 minutes; public 6.25 minutes. The remaining OOF gap is reported above; format repairs do not recover missing/truncated or semantically incorrect generated plans.

Tests: **205 passed** with `.venv/bin/python -m unittest discover -s tests`; log: `artifacts/task14/tests.log`. Synthetic regressions cover schema order, scalar merge precedence and dropping, table semantics, recursive children, one-element arrays, conflict preference, question-gated comparison inference, and exemplar selection/isolation.

Recovery bundle: `artifacts/task14/task14.bundle`; commit details: `artifacts/task14/commit.txt`. The workspace marks .git read-only, so the bundle commit is created in an isolated checkout based on 7fafcee. Runtime outputs and the bank remain under ignored artifacts paths; reproduction scripts and this report are included in the bundle commit.
