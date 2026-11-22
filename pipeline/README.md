# TASK 05 pipeline

Cloud runtime estimate: approximately 1–4 hours per six-sample split run,
plus a second train run after bootstrap. This is a planning estimate, not a
measured vLLM throughput claim. Generation length, Qwen reasoning tokens,
concurrency and hardware dominate. No full-data pipeline stage runs locally.

Assumes TASK 03 canonical artifacts and profiles already exist under
`artifacts/canon/<business_id>/` and `artifacts/profiles/<business_id>.json`,
with TASK 04 engine code available. Run inside the cloud with the existing
Python environment and vLLM at `http://localhost:8000/v1`, model `qwen3-14b`,
reasoning parser enabled. No downloads or package installation are required
by these commands:

```bash
cd /marimo/work/zaic/datamate
python -m pipeline.benchmark --rows 500000 --repeats 20
python -m pipeline.run --split train --stage all --n 6 --workers 4 --concurrency 32 --data-root /marimo/work/zaic --run-dir artifacts/runs/train_round0 --bank artifacts/exemplars/round0_empty.jsonl
python -m pipeline.bootstrap --run-dir artifacts/runs/train_round0 --data-root /marimo/work/zaic --out artifacts/exemplars/bank.jsonl --refresh
python -m pipeline.run --split train --stage all --n 6 --workers 4 --concurrency 32 --data-root /marimo/work/zaic --run-dir artifacts/runs/train_round1 --bank artifacts/exemplars/bank.jsonl
python -m pipeline.calibrate --run-dir artifacts/runs/train_round1 --data-root /marimo/work/zaic --out artifacts/runs/train_round1/calib.json
python -m pipeline.run --split public --stage all --n 6 --workers 4 --concurrency 32 --data-root /marimo/work/zaic --run-dir artifacts/runs/public_round1 --bank artifacts/exemplars/bank.jsonl --calibration artifacts/runs/train_round1/calib.json
```

`round0_empty.jsonl` must be absent or empty. The final submission is
`artifacts/runs/public_round1/pred_public.jsonl`. Nothing reads public answers.
Bootstrap and calibration open only `train/answers.jsonl`; the official scorer
is imported as code for answer comparisons. No call opens reference paths on
behalf of the scorer.

The benchmark uses one synthetic 500k-line shop and reports load time separately
from warm scalar and grouped/ranked query times. The target is <50 ms for typical
queries after load; verify this on the cloud hardware. It is not claimed from
local tiny-fixture tests. Canonical dictionaries remain available for the existing
API; cached pandas views serve sales/order reductions. Uncommon stock/debt/lot
measures retain their reference implementations. Canonical tables should remain
immutable for a Shop's lifetime; `as_of` can change between questions.

`--stage gen`, `exec`, and `vote` also work independently with the same options.
Rerun an interrupted command unchanged. Generation resumes by completed request;
execution resumes by sample, repairing a partial trailing JSONL record, and
checkpoints each completed shop. At most 16 execution workers run; default 4
limits simultaneous shop residency. Generation processes one shop at a time.
Changing questions, bank, canon/profile files, model, n, token limit, endpoint,
or implementation requires a fresh run directory. Calibration can be changed
without regenerating. To apply an existing train calibration:

```bash
python -m pipeline.calibrate --calibration artifacts/runs/train_round1/calib.json --apply-run artifacts/runs/public_round1
```

Each run contains `run.json`, `summaries.jsonl`, interned prompt batch files,
`responses.jsonl`, `specs.jsonl`, `exec.jsonl`, `pred.jsonl` (candidate plus vote
features), `pred_<split>.jsonl` (submission format), and `progress.log` with ETA.
The runner retries failed requests; unresolved generation failures exit nonzero
and remain retryable. Invalid plans/executor errors abstain; missing capability
and fully out-of-range periods produce normal unanswerable votes. Ties abstain.
One reference and n−1 additional completions are executed independently with thinking disabled, temperature 0.7, top_p 0.8, and top_k 20.
Answer clustering uses evaluator comparisons, preserving accents, list order,
table column mapping and floating-point tolerance. The voter accepts named
sources and includes all expected samples in its denominator.

Bootstrap retains correct executions and deduplicates by semantic plan shape.
Retrieval combines words and character trigrams over accent-stripped text,
uses TF-IDF similarity, and excludes exemplars with the same question ID.
Only train-tagged bank entries are accepted. Rulebook general sections include
§9; industry sections are selected from capability/field/value keywords.
Shop summaries cap value lists at 60 entries and retain total distinct counts.
Profile confidence is the minimum available confidence for used capabilities
and dimensions; absent confidence uses 0.5. Execution traces also record entity
confidence, measure kind, validity, executor errors and vote disagreement.

Calibration fits a separate vote-share threshold per candidate output type on
train, maximizing `(correct-wrong)/N`, and prints/saves the PA/coverage curve.
Ties in PA choose a higher threshold. Unseen output types abstain. This is a
training fit, not a held-out performance estimate; no optional logistic model is
trained. Vote features are retained for later shop-held-out analyses.

Offline synthetic verification:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

TASK 13 calibration uses leave-one-shop-out folds on train. Each shop's
thresholds are fitted using only the other shops. Three simple models compete
by pooled OOF PA: type, type plus conservative derivation dependency, and those
features plus exact/fuzzy entity confidence. Unseen strata abstain. Model
selection itself uses OOF results, so report the remaining selection optimism.
`pred_train_oof.jsonl` stores the held-out predictions; `calib.json` stores
fold thresholds, candidate OOF PA, and the selected full-train thresholds for
public deployment. The ordinary `pred_train.jsonl` is the in-sample comparison.
