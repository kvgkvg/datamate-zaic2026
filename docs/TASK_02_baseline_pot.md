# TASK 02 — Baseline: Program-of-Thought over raw data (insight run)

Goal: the simplest LLM-only system, to measure WHERE errors come from (reading data,
period parsing, rule edge cases, answer formatting, unanswerable). Not the final design.

## Infra facts
- GPU lives on a marimo cloud; a vLLM OpenAI-compatible server runs THERE at
  http://localhost:8000/v1, model name `qwen3-14b` (Qwen3-14B, max_model_len 32768).
  It is reachable ONLY from inside the cloud kernel. Upload bandwidth local->cloud is ~75 KB/s,
  so send prompts, not data. Code executes LOCALLY on local data.
- `scripts/cloud.py` (already exists, stdlib, uses curl) gives `run(code)`, `push(path, dest)`,
  `sh(cmd)`. Add `pull(remote_path, local_path)` (remote prints base64 in chunks of ~5 MB).
- Your sandbox has no network: write the code + offline tests; the Claude session will run the
  cloud steps. Don't try to reach the cloud yourself.

## Deliverables
1. `llm/batch.py`
   - `prepare(requests_jsonl)` -> each line `{"id", "messages", "temperature", "max_tokens",
     "n", "extra"}`; dedupe a shared prefix: allow a `"context_id"` that points to a
     `contexts.jsonl` (system prompt + shop context) so the upload is small.
   - `remote_runner.py` (a script that will be pushed to the cloud and run there with
     `python remote_runner.py in_dir out.jsonl --concurrency 64`): async calls to the vLLM
     server (use `openai` AsyncOpenAI if importable, else `aiohttp`/`httpx`), retries, writes
     `{"id","choices":[text...],"usage"}`, resumable (skips ids already in out.jsonl), logs
     progress + ETA to `progress.log` every 30 s.
   - `run_cloud_batch(requests_jsonl, out_jsonl)`: push inputs, launch runner detached with
     nohup, return immediately; `collect(...)` pulls results. NO polling loop.
2. `baseline/pot.py`
   - Prompt (Vietnamese/English mix ok): system = the split's rulebook.md (pass the path of the
     rulebook of the question's split: train/rulebook.md or public_test/rulebook.md) +
     output contract. User = shop README.md + compact schema derived from the inventory
     (per source: name, n_rows, columns with 3–5 example values and top values for
     low-cardinality columns; keep <= ~6k tokens per shop) + `as_of_date` + question.
   - Ask the model to write ONE python function `solve(frames, as_of)` where `frames` is the
     dict returned by `io/raw_reader.read_shop` (all strings), returning a dict exactly in
     submission format: `{"type":..., "answer":...}` or `{"type":"unanswerable","reason":...}`.
     Qwen3: disable thinking for this baseline (`chat_template_kwargs={"enable_thinking": False}`),
     temperature 0, max_tokens 2048. Extract the code block robustly.
   - Executor: run each solve() locally in a subprocess with timeout 60 s, frames loaded once per
     shop and cached (pickle under artifacts/cache/). Any exception/timeout/invalid format ->
     abstain, but record the error category.
   - Write `artifacts/runs/pot_baseline/{train,public}_pred.jsonl` and a `trace.jsonl` with
     id, code, stdout/exception, raw answer, error category.
3. `scripts/analyze_run.py RUN_DIR`: joins trace with eval errors (scripts/eval.py) and
   question clusters; prints PA/correct/wrong/abstain per cluster, per answer type, per shop;
   top exception types; writes `RUN_DIR/report.md`.
4. Offline test with a fake LLM (canned code) proving the pipeline end to end on 5 questions.

HARD RULES (same as TASK 01): no per-business hardcoding; gold/answers only in eval scripts.

## Before you start
Estimate wall-clock for (a) your implementation and (b) the cloud generation of 4000 prompts
(Qwen3-14B bf16 on one 96 GB RTX PRO 6000, ~6k-token prompts with shared prefixes, ~600 output
tokens) and (c) local execution of 4000 solve() calls. Put the estimates at the top of your
final report. Commit locally ("baseline: PoT over raw data"), no push.
