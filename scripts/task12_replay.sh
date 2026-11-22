#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
for pair in 'train_r2_lso train_r2_t12' 'public_r1_t11 public_r1_t12'; do
  read -r source target <<< "$pair"
  test ! -e "artifacts/runs/$target"
  mkdir -p "artifacts/runs/$target"
  cp "artifacts/runs/$source/specs.jsonl" "artifacts/runs/$target/specs.jsonl"
  cp "artifacts/runs/$source/run.json" "artifacts/runs/$target/run.json"
done
"$PY" - <<'PY'
import hashlib
import json
from pathlib import Path
for source,target in [('train_r2_lso','train_r2_t12'),('public_r1_t11','public_r1_t12')]:
    folder=Path('artifacts/runs')/target
    digest=hashlib.sha256((folder/'specs.jsonl').read_bytes()).hexdigest()
    (folder/'replay_origin.json').write_text(json.dumps(dict(source=source,specs_sha256=digest,
        generated=False,leave_shop_out=target.startswith('train'),workers=1),indent=2)+'\n')
PY
"$PY" -m scripts.task12_audit after > artifacts/task12/audit_after.log 2>&1
"$PY" -m scripts.task12_scoped_totals > artifacts/task12/scoped_totals.log 2>&1
"$PY" -m pipeline.run --split train --stage exec --run-dir artifacts/runs/train_r2_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task12/train_exec.log 2>&1
"$PY" -m pipeline.run --split train --stage vote --run-dir artifacts/runs/train_r2_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task12/train_vote.log 2>&1
"$PY" -m pipeline.calibrate --run-dir artifacts/runs/train_r2_t12 > artifacts/task12/calibrate.log 2>&1
"$PY" -m scripts.eval --pred artifacts/runs/train_r2_t12/pred_train.jsonl --split train --output-dir artifacts/task12/train_eval > artifacts/task12/train_eval.log 2>&1
"$PY" -m pipeline.run --split public --stage exec --run-dir artifacts/runs/public_r1_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off > artifacts/task12/public_exec.log 2>&1
"$PY" -m pipeline.run --split public --stage vote --run-dir artifacts/runs/public_r1_t12 --n 5 --workers 1 --max-tokens 1024 --thinking off --calibration artifacts/runs/train_r2_t12/calib.json > artifacts/task12/public_vote.log 2>&1
"$PY" -m scripts.task12_report
