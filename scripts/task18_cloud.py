"""Cloud-only regeneration and self-upload; Claude launches this, never local.

Run inside the updated checkout under /marimo/work with the active canon,
profiles, inventory, train inputs, exemplar bank, and ready vLLM Qwen3-14B server:
    python -m scripts.task18_cloud
Needs GH_TOKEN in the cloud environment (not in command arguments). No polling,
model download, server startup, or public-label access is performed here.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from datetime import datetime, timezone
import urllib.request

from scripts.common import ROOT, DATA_ROOT

REPOSITORY = 'kvgkvg/datamate-zaic2026'
RELEASE = 454238327


def upload(path):
    token = os.environ['GH_TOKEN']
    url = (f'https://uploads.github.com/repos/{REPOSITORY}/releases/{RELEASE}/assets'
           f'?name={path.name}')
    request = urllib.request.Request(url, data=path.read_bytes(), method='POST', headers={
        'Authorization':'Bearer '+token, 'Accept':'application/vnd.github+json',
        'Content-Type':'application/gzip', 'User-Agent':'datamate-task18'})
    with urllib.request.urlopen(request, timeout=300) as response:
        result = json.load(response)
    return {k:result[k] for k in ('id','name','size','browser_download_url')}


def main():
    if Path('/marimo/work') not in ROOT.parents:
        raise SystemExit('Cloud-only: checkout must be below /marimo/work')
    if not os.environ.get('GH_TOKEN'): raise SystemExit('GH_TOKEN is required for self-upload')
    # One readiness check, no polling. Claude starts vLLM before launching.
    with urllib.request.urlopen('http://localhost:8000/v1/models',timeout=20) as response:
        models = json.load(response)
    if 'qwen3-14b' not in {m['id'] for m in models['data']}:
        raise SystemExit('Ready vLLM server must expose qwen3-14b (Qwen/Qwen3-14B)')
    from pipeline.common import read, write, train_data, evaluator
    from pipeline.calibrate import fit
    from scripts.task17_replay import loso, metrics, MODEL
    from pipeline.vote import decide

    out = ROOT/'artifacts/task18/cloud'; out.mkdir(parents=True,exist_ok=True)
    run = ROOT/'artifacts/runs/train_t18_regenerated'
    status = dict(task=18,regenerated=True,split='train',n=10,model='qwen3-14b',
                  release=RELEASE,workers=1,calibration_family=MODEL,success=False)
    code_paths = [p for package in ('engine','pipeline','nlu','llm') for p in sorted((ROOT/package).glob('*.py'))]
    code_paths.append(Path(__file__).resolve())
    status['source_hashes'] = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in code_paths}
    error = None
    try:
        with (out/'pipeline.log').open('w') as log:
            subprocess.run([sys.executable,'-m','pipeline.run','--split','train','--stage','all',
                            '--run-dir',str(run),'--n','10','--workers','1','--concurrency','32',
                            '--max-tokens','2048','--thinking','off','--leave-shop-out',
                            '--model','qwen3-14b'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        questions, answers = train_data(run,DATA_ROOT)
        records = read(run/'pred.jsonl')
        if len(records)!=len(questions) or {r['id'] for r in records}!=set(questions):
            raise ValueError('Incomplete train run')
        score = evaluator(DATA_ROOT).score_single_prediction
        shops = sorted({q['business_id'] for q in questions.values()})
        predictions, folds = loso(records,questions,answers,score,shops)
        write(run/'pred_train_oof.jsonl',predictions)
        calibration = fit(records,answers,score,MODEL)
        calibration.update(folds=folds,evaluation='Fixed-family LOSO thresholds',
                           oof_pa=metrics(predictions,answers,score)['pa'])
        (run/'calib.json').write_text(json.dumps(calibration,indent=2)+'\n')
        write(run/'pred_train.jsonl',[dict(id=r['id'],**decide(r,calibration)) for r in records])
        status.update(overall=metrics(predictions,answers,score),
                      per_shop={shop:metrics([p for p in predictions if questions[p['id']]['business_id']==shop],
                                            answers,score) for shop in shops})
        baseline = json.loads((ROOT/'docs/TASK_17_metrics.json').read_text())['replay']
        status['baseline'] = baseline['after']
        status['delta'] = status['overall']['pa']-baseline['after']['pa']
        status['per_shop_delta'] = {shop:status['per_shop'][shop]['pa']-baseline['per_shop'][shop]['after']['pa']
                                    for shop in shops}
        status['success'] = True
    except Exception as exc:
        error = exc
        status['error'] = f'{type(exc).__name__}: {exc}'
    finally:
        (out/'status.json').write_text(json.dumps(status,indent=2)+'\n')
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        archive = ROOT/'artifacts/task18'/f'task18-cloud-{stamp}.tar.gz'
        with tarfile.open(archive,'w:gz') as target:
            target.add(out,arcname='task18/cloud')
            if run.exists(): target.add(run,arcname='task18/train_t18_regenerated')
        receipt = upload(archive)
        (out/'upload.json').write_text(json.dumps(receipt,indent=2)+'\n')
        print(json.dumps(dict(status=status,upload=receipt),indent=2))
    if error: raise error


if __name__=='__main__': main()
