#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
mkdir -p artifacts/task13
"$PY" - <<'PY'
import hashlib, json, shutil
from pathlib import Path
hashes=Path('artifacts/task13/source_hashes.json')
if not hashes.exists():
    files=['engine/comparison.py','engine/query.py','engine/measures.py','engine/period.py','nlu/integration.py','nlu/temporal.py','pipeline/calibrate.py','pipeline/vote.py','pipeline/prompt.py']
    hashes.write_text(json.dumps({name:hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in files},indent=2)+'\n')
for split, source, target in [('train','train_r2_t12','train_r2_t13'),('public','public_r1_t12','public_r1_t13')]:
    origin=Path('artifacts/runs')/source
    dest=Path('artifacts/runs')/target
    dest.mkdir(exist_ok=True)
    for name in ('run.json','specs.jsonl'):
        if (dest/name).exists():
            assert (origin/name).read_bytes() == (dest/name).read_bytes()
        else: shutil.copyfile(origin/name,dest/name)
    (dest/'replay_origin.json').write_text(json.dumps(dict(source=source,
        specs_sha256=hashlib.sha256((dest/'specs.jsonl').read_bytes()).hexdigest(),
        generated=False,workers=1),indent=2)+'\n')
PY
"$PY" -m pipeline.run --split train --stage exec --run-dir artifacts/runs/train_r2_t13 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task13/train_exec.log 2>&1
"$PY" -m pipeline.run --split train --stage vote --run-dir artifacts/runs/train_r2_t13 --n 5 --workers 1 --max-tokens 1024 --thinking off --leave-shop-out > artifacts/task13/train_vote.log 2>&1
"$PY" -m pipeline.calibrate --run-dir artifacts/runs/train_r2_t13 > artifacts/task13/calibrate.log 2>&1
"$PY" -m pipeline.run --split public --stage exec --run-dir artifacts/runs/public_r1_t13 --n 5 --workers 1 --max-tokens 1024 --thinking off > artifacts/task13/public_exec.log 2>&1
"$PY" -m pipeline.run --split public --stage vote --run-dir artifacts/runs/public_r1_t13 --n 5 --workers 1 --max-tokens 1024 --thinking off --calibration artifacts/runs/train_r2_t13/calib.json > artifacts/task13/public_vote.log 2>&1
