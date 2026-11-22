#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
"$PY" -m scripts.task12_annotations > artifacts/task12/annotations.log 2>&1
"$PY" -m pipeline.run --split train --stage exec --run-dir artifacts/runs/train_r2_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task12/train_refresh.log 2>&1
"$PY" -m pipeline.run --split train --stage vote --run-dir artifacts/runs/train_r2_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task12/train_vote.log 2>&1
"$PY" -m pipeline.calibrate --run-dir artifacts/runs/train_r2_t12 > artifacts/task12/calibrate.log 2>&1
"$PY" -m scripts.eval --pred artifacts/runs/train_r2_t12/pred_train.jsonl --split train --output-dir artifacts/task12/train_eval > artifacts/task12/train_eval.log 2>&1
"$PY" -m pipeline.run --split public --stage exec --run-dir artifacts/runs/public_r1_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off > artifacts/task12/public_refresh.log 2>&1
"$PY" -m pipeline.run --split public --stage vote --run-dir artifacts/runs/public_r1_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --calibration artifacts/runs/train_r2_t12/calib.json > artifacts/task12/public_vote.log 2>&1
"$PY" -m scripts.task12_audit after > artifacts/task12/audit_after.log 2>&1
"$PY" -m scripts.task12_report
