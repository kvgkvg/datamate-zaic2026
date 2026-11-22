# TASK 05 — End-to-end pipeline: question → QuerySpec (LLM) → engine → vote → answer/abstain

Runs ON THE CLOUD (data at /marimo/work/zaic/{train,public_test}, code at
/marimo/work/zaic/datamate, vLLM at localhost:8000 model `qwen3-14b`, reasoning parser on so
`reasoning_content` is separate from `content`). Local machine has 14 GB RAM: never run
full-data steps locally; tests use tiny synthetic data.

## Techniques (and why)
- Semantic layer: LLM emits only a QuerySpec (engine/query.py); engine computes (TASK 04).
- Structured output: vLLM `structured_outputs: {"json": QuerySpec.model_json_schema()}`.
- Dynamic few-shot by retrieval (DAIL-SQL, 2308.15363): exemplar bank of (question, as_of,
  shop capabilities summary, QuerySpec). Built by bootstrapping on TRAIN only (STaR-style):
  generate specs for train questions, execute, keep specs whose answer matches the train
  answer (`train/answers.jsonl`, allowed for training data), dedupe by spec shape. At inference
  retrieve top-k (k=6) exemplars by BM25/char-ngram similarity on accent-stripped question
  (rank_bm25 or own TF-IDF; no extra model download needed). Exemplar bank is a build artifact
  (`artifacts/exemplars/bank.jsonl`), produced only from train; NEVER from public gold.
  Round 0 (no bank yet) uses 0-shot with the catalog.
- Self-consistency over executions (ReFoRCE 2502.00675; execution-based clustering
  2603.27098): n samples (default 6: 1 greedy + 5 at T=0.7) → execute each → cluster by
  normalized answer (evaluator-equivalent comparison) → winner + vote share. Optional second
  model (Qwen3-8B) for ensemble diversity later; design the voter for multiple sources.
- Selective answering under −1 penalty (TrustSQL 2403.15879): decide answer / unanswerable /
  abstain from features: vote share, #distinct answers, executor errors, spec validity, measure
  kind, entity-resolution confidence, profile confidence of used fields. Threshold(s) learned
  on TRAIN by maximizing PA (simple per-output-type τ grid; optionally logistic regression on
  features with cross-validation by shop to avoid overfitting to a shop). Report the curve.
- Unanswerable: the spec may choose `measure="unanswerable"` with reason (concept absent from
  catalog / shop has no such info) and the engine raises Unanswerable on missing capability or
  period fully outside data. Unanswerable is a normal vote option (must win the vote too).

## Deliverables
1. `pipeline/prompt.py`: builds messages per question: system = engine catalog filtered by
   the shop's capabilities + period/dimension rules + output-type rules (rulebook §9) +
   the industry section of the split's rulebook relevant to the shop's capabilities (retrieve
   sections by capability keywords, not by shop id) ; user = as_of (with weekday), question,
   shop summary (tables, key categories/units/payment methods/channels lists, data range),
   retrieved exemplars.
2. `pipeline/run.py` (cloud): `--split train|public --stage gen|exec|vote|all --n 6`.
   gen: batch requests through llm/remote_runner (local to cloud, same process) ; exec:
   multiprocessing pool (≤16 workers) grouped by shop so each worker loads one shop's canon
   once; vote; write `artifacts/runs/<run>/{specs,exec,pred}.jsonl` + `pred_<split>.jsonl`
   in submission format. Resumable. progress.log with ETA.
3. `pipeline/bootstrap.py` (train only): build/refresh exemplar bank from a train run.
4. `pipeline/calibrate.py`: learn abstain thresholds on train run, write `calib.json`,
   print PA vs coverage table; apply to any run.
5. Engine performance: the engine currently iterates Python dicts. Before running at scale,
   vectorize hot paths with pandas (sales/orders/revenue/counts/grouping/ranking/period
   filtering) keeping the same public API and making all existing tests pass. Target: a
   typical query < 50 ms on a 500k-line shop after load.
6. Engine fix: `weekday_average_revenue` must divide by the number of weekday-X dates in the
   period (rulebook public §2), not total days. Audit other "trung bình" measures similarly.
7. Tests with fake LLM + synthetic canon.
Report: time estimate first; files; tests; exact cloud command sequence (Claude runs it).
Commit locally (bundle with named branch if .git read-only). No push.
