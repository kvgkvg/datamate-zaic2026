#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
mkdir -p artifacts/task14
"$PY" - <<'PY'
import hashlib, json, shutil
from pathlib import Path
for split in ('train','public'):
    origin=Path('artifacts/runs')/f'{split}_r3'
    dest=Path('artifacts/runs')/f'{split}_r3_t14'
    dest.mkdir(exist_ok=True)
    for name in ('run.json','specs.jsonl'):
        if (dest/name).exists():
            assert (origin/name).read_bytes() == (dest/name).read_bytes()
        else: shutil.copyfile(origin/name,dest/name)
    (dest/'replay_origin.json').write_text(json.dumps(dict(source=str(origin),
        specs_sha256=hashlib.sha256((dest/'specs.jsonl').read_bytes()).hexdigest(),
        generated=False,workers=1),indent=2)+'\n')
files=[p for package in ('engine','nlu','pipeline') for p in sorted(Path(package).glob('*.py'))]
Path('artifacts/task14/source_hashes.json').write_text(json.dumps(
    {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
PY
"$PY" -m pipeline.run --split train --stage exec --run-dir artifacts/runs/train_r3_t14 --n 5 --workers 1 --thinking off --leave-shop-out > artifacts/task14/train_exec.log 2>&1
"$PY" -m pipeline.run --split train --stage vote --run-dir artifacts/runs/train_r3_t14 --n 5 --workers 1 --thinking off --leave-shop-out > artifacts/task14/train_vote.log 2>&1
"$PY" -m pipeline.calibrate --run-dir artifacts/runs/train_r3_t14 > artifacts/task14/calibrate.log 2>&1
"$PY" -m pipeline.run --split public --stage exec --run-dir artifacts/runs/public_r3_t14 --n 5 --workers 1 --thinking off > artifacts/task14/public_exec.log 2>&1
"$PY" -m pipeline.run --split public --stage vote --run-dir artifacts/runs/public_r3_t14 --n 5 --workers 1 --thinking off --calibration artifacts/runs/train_r3_t14/calib.json > artifacts/task14/public_vote.log 2>&1
"$PY" -m scripts.build_bank > artifacts/task14/bank.log 2>&1
"$PY" -m scripts.task14_report
