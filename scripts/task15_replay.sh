#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
mkdir -p artifacts/task15
"$PY" - <<'PY'
import hashlib,json,shutil
from pathlib import Path
for split in ('train','public'):
    origin=Path('artifacts/runs')/f'{split}_r4'
    dest=Path('artifacts/runs')/f'{split}_r4_t15'
    dest.mkdir(exist_ok=True)
    for name in ('run.json','specs.jsonl'):
        if (dest/name).exists():
            assert (origin/name).read_bytes()==(dest/name).read_bytes()
        else: shutil.copyfile(origin/name,dest/name)
    (dest/'replay_origin.json').write_text(json.dumps(dict(source=str(origin),generated=False,
        specs_sha256=hashlib.sha256((dest/'specs.jsonl').read_bytes()).hexdigest(),workers=1),indent=2)+'\n')
files=[p for pkg in ('canon','engine','nlu','pipeline') for p in sorted(Path(pkg).glob('*.py'))]
Path('artifacts/task15/source_hashes.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
PY
"$PY" -m pipeline.run --split train --stage exec --run-dir artifacts/runs/train_r4_t15 --max-tokens 2048 --thinking off --n 5 --workers 1 --leave-shop-out > artifacts/task15/train_exec.log 2>&1
"$PY" -m pipeline.run --split train --stage vote --run-dir artifacts/runs/train_r4_t15 --max-tokens 2048 --thinking off --n 5 --workers 1 --leave-shop-out > artifacts/task15/train_vote.log 2>&1
"$PY" -m pipeline.calibrate --run-dir artifacts/runs/train_r4_t15 > artifacts/task15/calibrate.log 2>&1
"$PY" -m pipeline.run --split public --stage exec --run-dir artifacts/runs/public_r4_t15 --max-tokens 2048 --thinking off --n 5 --workers 1 > artifacts/task15/public_exec.log 2>&1
"$PY" -m pipeline.run --split public --stage vote --run-dir artifacts/runs/public_r4_t15 --max-tokens 2048 --thinking off --n 5 --workers 1 --calibration artifacts/runs/train_r4_t15/calib.json > artifacts/task15/public_vote.log 2>&1
"$PY" -m scripts.task15_report
