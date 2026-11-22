# TASK 09: screen noisy entity mentions

Entity resolution now accepts only product, category, customer, staff, supplier, active ingredient and brand dimensions (including their existing aliases). Language rules drop generic nouns, temporal expressions recognized by `nlu.temporal`, and measure phrases. Enum/flag mentions are ignored; existing filters retain their meaning. Drops are logged per execution and aggregated in `temporal.json`.

Exact accent-insensitive category matches take precedence over product matches, including names placed in product filters. Multiple product names that strictly contain a mention remain ambiguous without an exact category match. Exact product names and IDs retain normal resolution. A specific unresolved mention is tolerated only when a valid existing filter covers its dimension.

Question repair removes an equality filter `status=returned` when payment wording is its only return-like cue, while retaining independent return cues. The prompt explicitly identifies payment wording and limits entity mentions to entity dimensions.

## Replay results

Both before-replays were run on the unchanged TASK 08 implementation and exactly reproduced its summaries. Both after-replays used the same stored specs, official train evaluator and default 20-second question timeout. Shops ran sequentially with one resident shop. Gold answers were read only by evaluation; no generation, model download or model-size change was needed. Prompt changes affect future generation and are not measured by this stored-spec replay.

`PA = (correct − wrong) / number of samples`. C/W/A are official evaluator outcomes.

| Run | Stage | C | W | A | PA |
|---|---|---:|---:|---:|---:|
| 500 subset | Before | 192 | 77 | 231 | 0.230000 |
| 500 subset | After | 214 | 113 | 173 | 0.202000 |
| train_round0b (3,000 specs) | Before | 895 | 444 | 1661 | 0.150333 |
| train_round0b (3,000 specs) | After | 930 | 461 | 1609 | 0.156333 |

The requested screening reduces entity abstentions but may expose incorrect stored plans; assess PA alongside answer coverage. The 500 replay retained all 192 previously correct answers: 21 former abstentions became correct, 37 became wrong, and one formerly wrong answer became correct.

## Abstain reason histogram

These counts describe execution results of type `abstain`.

| Reason | 500 before | 500 after | round0b before | round0b after |
|---|---:|---:|---:|---:|
| ambiguous_entity | 91 | 34 | 141 | 127 |
| engine_exception | 1 | 2 | 1 | 1 |
| engine_gap | 54 | 70 | 176 | 186 |
| invalid_spec | 58 | 64 | 825 | 827 |
| timeout | 1 | 1 | 0 | 0 |
| unsupported_dimension | 24 | 0 | 51 | 0 |
| unverified_unanswerable | 2 | 2 | 467 | 468 |

Unanswerable execution reasons (separate from abstention):

| Reason | 500 before | 500 after | round0b before | round0b after |
|---|---:|---:|---:|---:|
| info_not_recorded | 0 | 0 | 1 | 1 |
| period_outside_data | 4 | 5 | 6 | 6 |

## Mention drop counts

| Reason | 500 after | round0b after |
|---|---:|---:|
| covered_unresolved | 6 | 0 |
| generic_phrase | 27 | 3 |
| measure_phrase | 1 | 0 |
| non_entity_dim | 89 | 162 |
| temporal_phrase | 5 | 1 |

## Validation and reproduction

All 160 tests passed (`artifacts/task09/tests.log`); `git diff --check` passed. Six synthetic regression tests cover mention screening and logging, category preference, product supersets, valid filter coverage, brand resolution and payment/return disambiguation. No gold values or dataset identities enter the new rules.

Run each replay sequentially:

```bash
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/exp_think_off --output-dir artifacts/task09/after_500
.venv/bin/python scripts/engine_debug.py --run artifacts/runs/train_round0b --output-dir artifacts/task09/after_round0b
.venv/bin/python -m unittest discover -s tests -v
```

Detailed results, summaries, histograms, audits and replay logs are in `artifacts/task09/{before,after}_{500,round0b}` and adjacent `.log` files.

The original `.git` is read-only. A local commit is packaged in `artifacts/task09/task09-entity-resolution.bundle` on branch `task09/entity-resolution`; nothing was pushed. The pre-existing untracked `docs/TASK_06_round0_fixes.md` is preserved and excluded.
