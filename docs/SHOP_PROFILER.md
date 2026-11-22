# Shop profiler (TASK 03)

The implementation estimate is 30–45 minutes. Cloud duration depends on the number
of sources selected in A and on vLLM throughput; each profiling call generates
three samples at temperature 0.6 and one greedy sample, with thinking enabled
and a 4096-token limit. Cloud execution is deferred to the connected Claude session.

`canon/schema.py` defines the bilingual canonical vocabulary. `canon/profile.py`
defines the JSON contracts for runtime knowledge. `canon/profiler.py` prepares
guided-JSON calls, votes by field (greedy breaks ties), and records agreement in
`artifacts/profiles/<shop>.json`. There are no shop headers or shop rules in solver
code. All fixtures and their source headers are under `tests/`.

Stages A, B and C each produce one batch covering all selected shops. B uses one
small call per logical-table/source pair, so differently named split headers can
map independently. C contains value-map calls per logical table and independent
D (units) / E (README date range) calls for each shop. C reads raw columns locally
to provide every distinct relevant value when cardinality is at most 200; larger
columns use the 15 most frequent values. Only prompts go to the cloud. README text
is preserved; source statistics are selected per task to limit context size.

The builder unions splits, applies header overrides and bounded fill-down, parses
canonical types, removes exact duplicate sale rows within an order, joins by code
or unambiguous name/alias, and resolves base-unit quantities. Missing conversions
stay unknown. `cost_per_unit` remains the cost per sold unit. Unmapped columns
survive as collision-safe `x_*` columns with README descriptions in the profile;
line extensions are also available in `extra`. Multiple distinct extras on a
flattened order survive as lists. Domain-specific sources stay in `other:<name>`
tables. Source data is never changed.

Tables live in `artifacts/canon/<shop>/` with `manifest.json`, which lists present
tables, explicit capability flags, parse counts, join counts, and duplicate counts.
Storage uses parquet with JSON encoding for structured object columns, or pickle
when pyarrow is unavailable. Use `canon.builder.load_tables()` to restore the
structured columns and diagnostics. Only locally produced pickles should be read.
Optional tables that were present in a previous build are removed when absent in
the new manifest. No absent optional table is created.

Validation writes `<shop>.report.md` and `<shop>.report.json` beside the profile.
Reports give matched/total counts, ratios, requirements and failing examples.
Parse success must be strictly greater than 0.98; status, joins, quantities,
arithmetic and totals require full coverage (money tolerance: one dong).
Unavailable optional comparisons are explicitly N/A. Due dates, expiry dates,
and birthdays are not constrained to the dataset's transaction range. The final
README date includes that whole day. Validation failure exits nonzero.

Repair requests contain failing checks, examples and affected profile slices.
One collected repair is allowed per shop. Collection automatically rebuilds and
validates, persists the repair counter, and exits nonzero if failures remain.
It never silently drops data or retries another repair round.

## Flat sales exports and affected reruns

Role `sales` represents one item per row with order fields repeated on each row
(mỗi dòng một mặt hàng của đơn, thông tin đơn lặp lại trên các dòng).
Both `sales` and `lines` accept the union of Order and Line fields. The builder
fills down order IDs within each source, derives order headers, and chooses the
most frequent non-null header value on conflicts (ties keep the first value).
Explicit order headers take precedence; line headers fill their missing fields.
Conflict counts and skipped tables/sources/rules appear in diagnostics. Invalid,
cyclic, or incomplete conversions remain unknown with warnings. Conflicting
conversion definitions prefer the conversion table, then frequency (ties first).
A shop with no usable sales data is fatal; other shops continue building.

Existing profiles upgrade deterministically: `lines` becomes `sales` when no
`orders` table exists. Pending B/C tables persist in the profile, including
sales/line mappings without order fields, missing order IDs, and status-like
extra value maps without a canonical status mapping. No Stage A call is needed.

```bash
python -m canon.run stage B --only-affected
# Run the prepared B_affected batch on the cloud and retrieve responses.jsonl.
python -m canon.run stage B --only-affected --collect
python -m canon.run stage C --only-affected
# Run C_affected on the cloud and retrieve responses.jsonl.
python -m canon.run stage C --only-affected --collect
```

Affected C prepares only table rules; it preserves unit/date-range settings.

Stage B constrains mapping targets to the table role's canonical fields plus `extra`.
Sales/lines include both Order and Line fields; domain-specific `other:*` tables
may reuse the union of canonical fields. To remap only tables with invalid existing
targets, prepare offline with `python -m canon.run stage B --only-invalid`.
This logs table/request counts and writes `artifacts/profiler/B_invalid`.
After retrieving responses, merge with `python -m canon.run stage B --only-invalid --collect`.
Delivery mappings also support optional `product_id`, `product_name`, `qty`, `unit`,
and `vehicle_plate` fields.
Collection merges existing profiles and clears only the completed pending stage.
C must be prepared again after B changes mappings; stale C collection is rejected.
For RAM-limited local request preparation, `stage C --only-affected
--inventory-only` uses cached inventory values, marking incomplete samples.
Regenerate C on the cloud after collecting B to include current mappings and
full distinct values. Original A/B/C batches remain in their own directories.

## Offline verification

```bash
cd /home/kvgkvg/Documents/ZAIC/datamate
source .venv/bin/activate
python -m unittest discover -s tests -v
```

The fake LLM uses three handwritten JSON fixtures and the existing async batch
runner. Tests exercise all stages, disagreement/confidence, CSV/raw-reader reuse,
split unions, parsing, duplicates, fill-down boundaries, name/alias joins, chained
table conversions, all return encodings, extras, absent capabilities, parquet and
pickle, numerical failures, and one repair followed by rebuild/validation.

## Commands for the connected Claude session

Run these commands from this repository, where the existing cloud credentials and
TASK 02 transport work. Launch returns immediately. **Wait for each detached batch
to finish before collecting and starting the next stage.** Check `finished: true`
and `failed: 0` in that stage's last progress record. There is no automatic polling.

```bash
cd /home/kvgkvg/Documents/ZAIC/datamate
source .venv/bin/activate

python -m canon.run stage A --shops all --launch
python -m scripts.cloud sh 'tail -n 1 /marimo/work/shop_profiler/A/progress.log'
# After A finishes:
python -m canon.run stage A --shops all --collect --pull

python -m canon.run stage B --shops all --launch
python -m scripts.cloud sh 'tail -n 1 /marimo/work/shop_profiler/B/progress.log'
# After B finishes:
python -m canon.run stage B --shops all --collect --pull

python -m canon.run stage C --shops all --launch
python -m scripts.cloud sh 'tail -n 1 /marimo/work/shop_profiler/C/progress.log'
# After C/D/E finish:
python -m canon.run stage C --shops all --collect --pull

python -m canon.run stage build --shops all
python -m canon.run stage validate --shops all
```

If validation reports failures, run the following once. A failed build writes
validation reports too, so the standalone validate command may also exit nonzero.

```bash
python -m canon.run stage repair --shops all --launch
python -m scripts.cloud sh 'tail -n 1 /marimo/work/shop_profiler/repair/progress.log'
# After repair finishes (collection also rebuilds and validates):
python -m canon.run stage repair --shops all --collect --pull
```

If every shop already passes, repair preparation produces no requests and launches
no job; skip its collection. Inspect any remaining failed reports after one repair.

Without `--launch`, stages only prepare local inputs. Without `--pull`, `--collect`
only ingests the local `artifacts/profiler/<stage>/responses.jsonl`, so the entire
workflow can be tested offline. Incomplete or invalid responses are rejected before
any profiles are saved. Existing responses cannot be reused after changed prompts;
archive the stage directory and the remote stage directory before starting a new
profiling run. Do not archive/reset profiles to bypass the single repair limit.
