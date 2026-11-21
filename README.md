# DataMate foundation

This repository implements TASK 01: raw ingestion, inventories, local scoring,
and question analysis. It has no solver, LLM calls, or business-specific mappings.
All input data stays read-only in the parent directory. All generated files go
under this repository's ignored `artifacts/` directory.

## Layout

- `io/raw_reader.py`: `read_shop(path) -> dict[str, pandas.DataFrame]`.
- `scripts/inventory.py`: profile all 30 train and 14 public shops.
- `scripts/eval.py`: official scoring and wrong-answer diagnostics; evaluation only.
- `scripts/question_stats.py`: regex intent analysis; analysis only.
- `scripts/common.py`: paths, duplicate-safe JSONL loading, shop discovery.
- `tests/test_foundation.py`: synthetic reader/profile checks and evaluation wiring.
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
