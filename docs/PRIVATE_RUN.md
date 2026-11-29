# Private split inference

This runs the current pipeline on `private_test_v2`, with no private labels or
public scoring. The local input package has 500 questions and 17 shops, discovered
from questions and directories; no business identifiers are hardcoded. New industry
exports retain the existing profiler's `other:*` table handling and the private
rulebook is used for generation. This does not add new engine measures or establish
accuracy on the unlabeled split.

The frozen production calibration is
`artifacts/runs/train_r4x10/calib.json` (pre-TASK-18, train-only,
`type_provenance_entity`, recorded train OOF PA 0.6673333333). TASK 18 regeneration
is a separate experiment, so this job does not refit or silently substitute its
calibration. The package also freezes `artifacts/exemplars/bank.jsonl`; repeated
question IDs in that bank are valid. Input checksums and calibration provenance
are stored in the manifest and every checkpoint.

## Local preparation

From the existing checkout, with `GH_TOKEN` exported in the environment (never
put the token in a command argument):

```bash
cd /home/kvgkvg/Documents/ZAIC/datamate
.venv/bin/python -m scripts.package_private --upload
.venv/bin/python -m scripts.private_cloud --dry-run
```

The helper writes `artifacts/private/private-inputs.tar.gz` and uploads it to
release **454238327** of **kvgkvg/datamate-zaic2026**. It packages only
`questions.jsonl`, `rulebook.md`, `calendar.csv`, raw `data/` files and READMEs,
plus the frozen train bank/calibration, official evaluator **code only**, and a checksum manifest. No answers,
external reference directories, credentials, or model weights are packaged.
Without `--upload`, it only creates the local archive. Existing release assets
are never replaced. If the asset already exists, reuse it; for changed inputs:

```bash
.venv/bin/python -m scripts.package_private --output artifacts/private/private-inputs-v2.tar.gz --upload
```

Then launch with `--input-asset private-inputs-v2.tar.gz` on a **fresh** artifact
workspace, with `--resume none`. Do not mix changed inputs with existing state.
Local inventory results are in `artifacts/private/inventory/`; the cloud rebuilds
inventory from its downloaded inputs, so local results need no separate transfer.
Completed local inventory: **17 shops, 284 sources, 713,970 raw rows**; the
summary is `artifacts/private/inventory_summary.json`. The packaged input
roundtrip verified all **79 file checksums**, including the evaluator code.

## Cloud launch — Claude runs these commands

Prerequisites: the checkout is at `/marimo/work/zaic/datamate`, its Python has the
repository dependencies and an OpenAI-compatible HTTP client, and the existing
cloud vLLM serves **Qwen/Qwen3-14B** as **qwen3-14b** at `localhost:8000`.
`GH_TOKEN` must be exported in that sandbox. The runner does not install/download
models or start vLLM. No train/public raw data is needed. The input asset supplies official evaluator
code at `/marimo/work/zaic/tools/evaluator.py` for execution-equivalent voting;
only its pure scoring function is called, with candidate answers as both inputs.

```bash
cd /marimo/work/zaic/datamate
git pull --ff-only origin main
python -m scripts.private_cloud --dry-run
nohup python -u -m scripts.private_cloud --resume latest --budget-minutes 50 --checkpoint-minutes 20 > /marimo/work/private_cloud.log 2>&1 < /dev/null &
```

The script downloads/extracts the input asset to
`/marimo/work/zaic/private_test_v2`. Its stages are:

1. Inventory each shop.
2. Profile A, B, C (including D units and E date range), then F. The same four
   choices per request and Qwen endpoint as the existing profiler are used.
   F uses bounded real-row preparation and the existing README evidence,
   reference, and full-data gates at collection; there is no inventory-only or
   large-shop gate bypass. Gate decisions are saved beside each profile.
3. Build and validate canon, one resident shop at a time. A blocking failure
   invokes the existing single LLM repair round and rebuild/validation; a second
   failure stops the job with reports instead of silently continuing.
4. `pipeline.run` gen: `--split private --n 10 --thinking off --model qwen3-14b`,
   concurrency 32, max_tokens 2048, frozen train exemplar bank.
5. `pipeline.run` exec with workers=1, then vote using the frozen train calibration.
6. Validate sample/ID completeness and write the official submission records.

Generation thinking is off; profiler A–E retain their existing thinking settings,
and evidence stage F retains its existing thinking-off setting. The runner's
per-stage logs contain progress and measured ETA. No cloud job was launched while
preparing this change.

## Checkpoints, resume and outputs

Approximately every 20 minutes, including during long stages, the parent streams
a partial tarball to the release. At completion, failure or the 50-minute budget,
it uploads a final tarball as well. Names are unique:
`private-checkpoint-<UTC>-partial-<suffix>.tar.gz` and
`private-checkpoint-<UTC>-final-<suffix>.tar.gz`. A final archive can represent an
incomplete run: inspect `private/state.json` and its `success` field.
Upload attempts retry; a network outage can still prevent preservation, so check
`uploaded` messages in `/marimo/work/private_cloud.log` before sandbox expiry.

Each archive contains `private/`: inventory, profiles and F gate reports, canon,
profiler requests/responses, generation requests/responses/specs, execution rows,
votes, frozen inputs, logs and completion state. Raw private data is in the input
asset rather than duplicated in checkpoints. Batch contexts are reconstructed
from preserved requests. Completed stages are skipped; interrupted JSONL tails
are repaired by the existing runners; an incomplete canon stage is rebuilt.
Input and code content hashes reject incompatible resumes. Timestamp changes on
tar extraction do not invalidate generation. Existing pre-change generation run
directories have an older identity format and should use fresh directories for
new generation; exec/vote replay remains supported.

On a replacement sandbox with the same checkout/version and ready vLLM, export
`GH_TOKEN` and run the same launch command. `--resume latest` downloads the latest
checkpoint by release asset ID when no local state exists. Local state takes
precedence in the same sandbox. To restore a specific archive on a fresh sandbox:

```bash
python -u -m scripts.private_cloud --resume private-checkpoint-YYYYMMDDTHHMMSSZ-partial-SUFFIX.tar.gz
```

On success the submission is at both
`/marimo/work/zaic/datamate/submission_private.jsonl` and
`artifacts/private/submission_private.jsonl`. The final release tarball contains
`private/submission_private.jsonl`. It has one record per question in input order:
`{"id": ..., "type": ..., "answer": ...}`; abstain/unanswerable omit `answer`.
Internal execution evidence/reason codes are excluded, as permitted by the official
format. Retrieve a final asset locally (with GitHub CLI authenticated via GH_TOKEN):

```bash
gh api repos/kvgkvg/datamate-zaic2026/releases/454238327/assets --paginate --jq '.[] | [.id,.name] | @tsv'
gh api -H 'Accept: application/octet-stream' repos/kvgkvg/datamate-zaic2026/releases/assets/ASSET_ID > /tmp/private-final.tar.gz
tar -xzf /tmp/private-final.tar.gz -C /tmp private/submission_private.jsonl
cp /tmp/private/submission_private.jsonl submission_private.jsonl
```

## Planning ETA

Estimates depend on GPU throughput, source formats, and repair needs. These are
planning ranges, not measured cloud timings for this split:

| Stage | ETA |
|---|---:|
| Local package and upload | 1–3 min |
| Cloud input download/checkpoint restore | 1–4 min |
| Inventory (17 shops, serial) | 1–3 min |
| Profiler A | 5–12 min |
| Profiler B | 8–20 min |
| Profiler C + D + E | 8–18 min |
| Evidence-gated F | 5–12 min |
| Canon build + validate, serial | 2–8 min |
| Optional single repair | 2–8 min per failing shop |
| Gen (500 questions × 10) | 10–25 min |
| Exec (5,000 samples, serial shops) | 5–20 min |
| Vote + submission | <1 min |
| Each checkpoint/final upload | 1–4 min |

Stages are interleaved by shop through canon, so the first budget may finish some
shops completely. Allow roughly **1–2 hours across 2–3 sandboxes**, longer if many
repairs/timeouts occur. The script stops at 50 minutes to reserve upload time;
nonzero exit on budget exhaustion is expected and the next launch resumes it.

## Verification

```bash
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m py_compile scripts/private_cloud.py scripts/package_private.py
.venv/bin/python -m scripts.private_cloud --dry-run
```

Tests use synthetic private data and canned model responses. No local model
inference or cloud launch is part of verification.
The complete suite passed **292 tests**; syntax compilation, offline dry-run,
input archive extraction/checksums, and `git diff --check` also passed.
