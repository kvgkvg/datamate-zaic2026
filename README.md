# DataMate foundation

This repository implements TASK 01 (raw ingestion, inventories, scoring and
question analysis) and TASK 02 (a Program-of-Thought baseline over raw data).
The baseline generates code in the cloud and executes it locally, with no business-specific mappings.
All input data stays read-only in the parent directory. All generated files go
under this repository's ignored `artifacts/` directory.

## Layout

- `io/raw_reader.py`: `read_shop(path) -> dict[str, pandas.DataFrame]`.
- `scripts/inventory.py`: profile all 30 train and 14 public shops.
- `scripts/eval.py`: official scoring and wrong-answer diagnostics; evaluation only.
- `scripts/question_stats.py`: regex intent analysis; analysis only.
- `scripts/common.py`: paths, duplicate-safe JSONL loading, shop discovery.
- `tests/test_foundation.py`: synthetic reader/profile checks and evaluation wiring.
- `llm/batch.py`, `llm/remote_runner.py`: compact prompt upload, detached generation,
  resumable async requests, and explicit collection.
- `baseline/pot.py`, `baseline/_worker.py`: prompts, cached raw frames, subprocess execution.
- `scripts/analyze_run.py`: join execution traces, eval diagnostics, and question clusters.
- `tests/test_pot.py`: five-question fake-LLM integration and offline failure-path checks.
- `docs/TASK_01_foundation.md`: original specification.
- `artifacts/inventory/<shop>.json`, `SUMMARY.md`, `verification.json`: generated inventories.
- `artifacts/eval/<prediction-stem>_errors.jsonl`: wrong predictions with question,
  business, as-of date, prediction, and reference. Abstentions are not wrong items.
- `artifacts/analysis/question_clusters.md`: full cluster table and up to five
  examples **per split** for each cluster.
- `artifacts/verification/`: verification logs, all-abstain predictions, and runtime report.

## Environment

Run from the `datamate` directory:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Python 3.10+ is supported. The supplied environment uses Python 3.14. Network
access was unavailable during initial setup. Six requested packages and their
needed dependencies were installed from local distributions; `pyarrow`, `duckdb`,
and `unidecode` could not be installed because no local distributions were
available. They remain in `requirements.txt`; repeat the installation command
when package-index access is available. The foundation commands do not depend
on these three packages. Accent stripping uses Python's Unicode tables.

## Run

```bash
.venv/bin/python scripts/inventory.py
.venv/bin/python scripts/question_stats.py
.venv/bin/python scripts/eval.py --pred ../submission_gold.jsonl --split public
.venv/bin/python scripts/eval.py --pred path/to/predictions.jsonl --split train
.venv/bin/python -m unittest discover -s tests -v
```

The inventory exits nonzero on any shop read failure, continues reporting other
shops, and records failures and header warnings in `verification.json`. It
prints elapsed seconds, successful shops, source count, and row count.

Generate all-abstain predictions from **questions only**, then verify PA = 0:

```bash
mkdir -p artifacts/verification
.venv/bin/python - <<'PY'
import json
from pathlib import Path
questions = Path('../public_test/questions.jsonl')
output = Path('artifacts/verification/all_abstain.jsonl')
with questions.open(encoding='utf-8') as source, output.open('w', encoding='utf-8') as target:
    for line in source:
        if line.strip():
            target.write(json.dumps({'id': json.loads(line)['id'], 'type': 'abstain'}) + '\n')
PY
.venv/bin/python scripts/eval.py --pred artifacts/verification/all_abstain.jsonl --split public
```

Gold self-evaluation must print PA = 1.0 over 1,000 public questions. It passes
the gold path directly to the evaluator; it never creates predictions from gold.
The scorer is imported unchanged from `../tools/evaluator.py`.

## Raw reader contract

Each CSV gets a relative filename key. Every Excel worksheet, including hidden
and empty sheets, and every SQLite table gets `filename::member`. Nested source
folders are supported. CSV decoding tries BOM-aware UTF-8/16/32, UTF-8, CP1258,
CP1252, then Latin-1; legacy encodings can be intrinsically ambiguous. Delimiters
are detected over parsed records, respecting quoted fields and title rows.

Cells are strings; absent cells/SQLite NULL are `''`. Literal `NA`, `null`,
Excel errors, whitespace, and leading-zero identifiers stay intact. Excel XML is
read directly so dates remain original serial strings or stored ISO text,
numerics keep their stored lexemes, and formulas remain formulas. Display number
formats are not applied, and formula values are not calculated. SQLite values
use string representations of their stored types; text stays exact. SQLite is
opened with `mode=ro`. No source files are copied or rewritten.

The header is the first row in the first 50 rows with at least 70% content-column
coverage and at least 60% nonnumeric labels. Content-column coverage excludes
blank formatting columns. Trailing blank rows/columns are omitted; internal
blank cells/rows remain. Titles preceding a detected header are retained in
`df.attrs['preamble']`. Header row numbers are 1-based. Blank or duplicate column
labels get unique generated names, with originals retained in metadata. If no
header qualifies, every row is preserved with generated column names and a
review warning. Reader exceptions include the shop and filename.

Because `io` is a Python standard-library package, do not use
`from io.raw_reader import ...`. From the workspace parent, import
`from datamate.io.raw_reader import read_shop`; the inventory script also exposes
`read_shop` when running within this directory.

## Inventory format and profiler input

Statistics cover all nonempty cells, not a sample. Each column has a non-null
ratio, distinct count, top 15 values with counts (or all if fewer), first five
distinct examples (or all if fewer), guessed kind, and parse success ratio. Ties
in the top values retain pandas' deterministic encounter order. Kind inference
is value based and frequency weighted. It is an exploratory hint: bare monetary
integers and Excel date serials remain integers without semantic context. Ratios
measure recognized syntax, not a promise that downstream business parsing works.

Small shop JSONs store `values` and `profiles` pools to avoid duplicating value
strings and identical profiles. `profile_fields` names each profile position;
`source.column_profiles` indexes `profiles`; top/example IDs index `values`.
To keep every shop near or below 30 KB **without dropping sources or statistics**,
large payloads are losslessly encoded as LZMA/base64 JSON. Their source-name/row
manifest stays readable. The full README, columns, metadata, and profiles remain
inside the payload. The later LLM profiler should use the provided decoder,
then select relevant source/column details for its prompt:

```python
from scripts.inventory import load_inventory
shop = load_inventory('artifacts/inventory/biz_101.json')
print(shop['readme'])
for source in shop['sources']:
    print(source['name'], source['n_rows'], source['columns'])
    for column, stats in source['column_stats'].items():
        print(column, stats['top15'], stats['examples'], stats['guessed_kind'])
```

`load_inventory` always returns ordinary dictionaries with literal value strings
and named statistics, regardless of the disk encoding. `SUMMARY.md` lists every
shop/source, row count, header row, and column without any decoding.

## Evaluation and analysis boundaries

Only evaluation and question-analysis scripts access answers/gold. The reader
and inventory have no reference-answer access. No code branches on a business
ID, known product, or a shop's specific column names. Intent clusters use ordered
keyword/regex rules over accent-stripped question text; reference types are
joined only after classification. They are coarse analysis buckets, with an
explicit needs-review cluster, and are not solver predictions.

Git ignores the venv, artifacts, output JSONL, tabular data copies, package caches,
and common secret/credential files. This repository has no configured remote.

## TASK 02: PoT baseline

Planning estimates: implementation + offline verification 45–75 minutes; cloud
code generation for 4,000 prompts 1–3 hours; local serial execution 15–45 minutes
when solves normally take less than a second beyond interpreter/pandas startup.
Cloud time assumes shared-prefix caching is active and roughly 250–800 aggregate
output tokens/s including scheduling/prefill overhead (2.4 million output tokens).
These are estimates, not cloud measurements. Shared-prefix cache settings, KV
capacity, long outputs and retries can change generation time substantially.
Each local call has a 60-second deadline; pathological calls extend local time.

The commands below run **from this repository on the local machine**. Only the
runner and the two files in `batch/` are uploaded. The marimo kernel invokes the
runner against its own `http://localhost:8000/v1`, model `qwen3-14b`. Supply
`MARIMO_TOKEN` in the Claude session's environment; set `MARIMO_URL` if the kernel
URL differs from the existing cloud helper default. No installation or network
access is needed to prepare prompts or run offline tests. In the cloud, at least
one of `openai`, `aiohttp`, or `httpx` must already be installed; the runner tries
them in that order.

Prepare and push the standalone runner and prompt bundle:

```bash
cd /home/kvgkvg/Documents/ZAIC/datamate
.venv/bin/python -m baseline.pot prepare
.venv/bin/python -m llm.batch push artifacts/runs/pot_baseline/batch --remote-dir /marimo/work/pot_baseline
```

Preparation reads the matching split's rulebook explicitly. It uses existing
inventories, generating a missing inventory from raw data if needed. It writes
`requests.jsonl`, `contexts.jsonl`, and an upload-only `batch/` directory under
`artifacts/runs/pot_baseline/`. All source names and row counts are retained.
Repeated monthly sheets share a schema layout and pooled representative examples
(3–5 values per column, or all when fewer exist); low-cardinality columns also
get top-value counts. The full shop README plus schema is capped at 18,000 UTF-8
bytes, a conservative estimate of roughly 6k tokens, excluding the system rulebook.
Long sample values may be abbreviated; full cell strings remain available locally.
Requests use temperature 0, max_tokens 2048, n=1 and disable Qwen thinking with
`extra.chat_template_kwargs.enable_thinking=false`.

Launch detached; this returns after printing the remote process ID:

```bash
.venv/bin/python -m llm.batch launch /marimo/work/pot_baseline/batch /marimo/work/pot_baseline/responses.jsonl --concurrency 64
```

There is no polling loop. To inspect status once when desired:

```bash
.venv/bin/python scripts/cloud.py sh 'tail -n 1 /marimo/work/pot_baseline/progress.log'
```

Progress is logged every 30 seconds plus startup/completion, with `total`,
`resumed`, `completed`, `failed`, `remaining`, `elapsed_s`, `eta_s`, and `finished`.
After `finished` is true and `failed` is zero, collect results and progress:

```bash
.venv/bin/python -m llm.batch collect /marimo/work/pot_baseline/responses.jsonl artifacts/runs/pot_baseline/responses.jsonl
.venv/bin/python -m llm.batch collect /marimo/work/pot_baseline/progress.log artifacts/runs/pot_baseline/progress.log
```

If generation ends with failures, inspect `runner.log` and
`responses_errors.jsonl` in the same remote directory. Relaunch the **same launch
command after the earlier process has stopped** to retry only incomplete IDs;
valid IDs in responses.jsonl are skipped. A partial final JSONL record left by an
interruption is removed on resume; interior corruption is rejected. Collect
only after generation has stopped to avoid downloading a partial JSONL line.

Execute all collected functions against local data, evaluate each split, and
produce the run report:

```bash
.venv/bin/python -m baseline.pot execute --responses artifacts/runs/pot_baseline/responses.jsonl
.venv/bin/python scripts/eval.py --pred artifacts/runs/pot_baseline/train_pred.jsonl --split train
.venv/bin/python scripts/eval.py --pred artifacts/runs/pot_baseline/public_pred.jsonl --split public
.venv/bin/python scripts/analyze_run.py artifacts/runs/pot_baseline
```

Each solve gets its own process and a fresh copy of frames from a per-shop pickle
under `artifacts/cache/`. Cache keys cover source paths, sizes, modification times
and raw-reader code. Standard output and standard error are captured separately
from return values. A timeout kills the process group. Missing generations,
extraction failures, exceptions, timeouts, raw-data failures and invalid formats
produce `type=abstain` predictions and distinct trace categories. Valid model
`unanswerable` returns remain predictions and are scored normally.

The executor writes `train_pred.jsonl`, `public_pred.jsonl`, and `trace.jsonl` in
the run directory. Traces include code, completion, usage, captured stdout/stderr
(last 20,000 characters each), raw answer, error category, exception type and
traceback. The evaluator additionally writes `*_scores.jsonl` (one score and
reference answer type per question) next to its existing `*_errors.jsonl` files.
Only the evaluator reads references. Analysis joins those outputs with traces
and question clusters, prints PA/correct/wrong/abstain per cluster, answer type,
shop, split and error category, and writes `report.md` in the run directory.

For isolated datasets or runs, use `--data-root`, `--run-dir`, `--inventory-dir`,
and `--cache-dir` on the PoT CLI; the evaluator accepts `--data-root` and
`--output-dir`, and analysis accepts `--data-root` and `--eval-dir`. The evaluator
and analysis defaults preserve the TASK 01 `artifacts/eval/` location.
`--split train` or `--split public` limits preparation/execution to one split.

The equivalent Python orchestration API is
`llm.batch.run_cloud_batch(requests_jsonl, out_jsonl)`: prepare, push, launch,
and return the job paths immediately. `llm.batch.collect(remote_path, local_path)`
performs a separate chunked base64 download (5 MiB per raw chunk, atomic local
replacement). Local outputs and raw data are never uploaded by that API.

Offline verification (synthetic data and canned code; no LLM endpoint):

```bash
.venv/bin/python -m unittest discover -s tests -v
```

The five-question integration checks prompt preparation for both split rulebooks,
generation/resume, local string-frame computation, official evaluation, and the
analysis report. The canned run intentionally yields three correct, one wrong,
and one abstention (combined PA 0.4); additional tests cover all three client
transports, retries/concurrency, progress, partial-write repair, chunked downloads,
cache reuse/invalidation, exceptions, invalid formats, and timeout termination.
