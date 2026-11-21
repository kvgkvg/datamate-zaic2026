# TASK 01 — Foundation (no LLM yet)

Workspace: /home/kvgkvg/Documents/ZAIC/datamate  (all code lives here; git repo).
Data (read-only): ../train/{questions.jsonl,answers.jsonl,rulebook.md,calendar.csv,data/<biz>/}
                  ../public_test/{questions.jsonl,rulebook.md,calendar.csv,data/<dev>/}
Gold for public test (read-only, for EVAL ONLY): ../submission_gold.jsonl
Official scorer: ../tools/evaluator.py (import `evaluate_dataset`, `score_single_prediction`; do not modify).

## HARD RULE
No per-business hardcoding (no `if biz == "biz_120"`, no column names of a specific shop
in code). Everything shop-specific must come from data/README at runtime. The solver will
later run on unseen shops. Never read answers/gold inside solver code — only in eval scripts.
Never copy gold answers into predictions.

## Deliverables
1. `git init`; `.gitignore` excluding `.venv/`, `artifacts/`, `*.jsonl` outputs, data copies,
   and anything containing secrets. Do NOT add a remote.
2. Python venv at `datamate/.venv` (python3 -m venv). requirements.txt with: pandas, openpyxl,
   pyarrow, duckdb, rapidfuzz, unidecode, pydantic, python-dateutil, tqdm. Install them.
3. `datamate/io/raw_reader.py`: generic reader that, for one shop folder, loads EVERY tabular
   source as raw DataFrames with no interpretation: csv (detect encoding incl. utf-8-sig,
   delimiter), xlsx (every sheet), sqlite (every table). Returns dict
   `{"<file>[::<sheet|table>]": DataFrame}` with all cells as strings (keep original text).
   Detect header row if the first rows are titles/blank (heuristic: first row whose non-null
   ratio is high and values are mostly non-numeric). Must succeed on all 30 train + 14 dev shops.
4. `scripts/inventory.py`: for every shop (train+public), write `artifacts/inventory/<shop>.json`
   containing: README text, list of sources, per source: n_rows, columns, per column:
   non-null ratio, n_distinct, top-15 values with counts, 5 example values, guessed kind
   (date/money/int/float/text/code) with parse success ratio. Also `artifacts/inventory/SUMMARY.md`:
   one section per shop (sources, row counts, columns). This inventory is the input the LLM
   profiler will read later, so keep each shop JSON compact (< ~30 KB).
5. `scripts/eval.py --pred P --split {train,public}`: scores with the official evaluator
   (train refs = ../train/answers.jsonl, public refs = ../submission_gold.jsonl), prints PA,
   per-type table, per-business table (join business_id from questions.jsonl), and writes
   `artifacts/eval/<name>_errors.jsonl` with question text, as_of_date, pred, ref for every
   wrong item.
6. `scripts/question_stats.py`: cluster questions of train+public by intent with simple
   keyword/regex features over accent-stripped text (this is ANALYSIS only, not the solver),
   output `artifacts/analysis/question_clusters.md`: cluster name, count train/public,
   answer-type distribution (train refs + public gold), 5 examples each.
7. `README.md` in datamate/ describing layout and how to run each script.

Verify: run inventory on all 44 shops without exceptions; run eval.py on
`../submission_gold.jsonl` for split public (must print PA = 1.0) and on an all-abstain file
(PA = 0). Report: any shop/source that failed to read or whose header detection looks wrong,
total runtime, and the cluster table.
Commit with message "foundation: raw reader, inventory, eval" (no push).
