"""Incremental cached-profile replay. No generation, models, or public scoring.

Reuse is restricted to legacy profiles with no TASK 16 conventions. In that case
all new convention operations are identity operations. Only goods-only COGS
changes existing execution semantics; retry every sample mentioning a dependent
measure, including nested outputs. Vote and calibration always run afresh.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from canon.profile import Profile
from pipeline.common import read, write
from scripts.common import ROOT

OUT = ROOT/'artifacts/task16'
DEPENDENT = {'cogs','gross_profit','net_profit','service_count'}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cost_dependency(value):
    if isinstance(value,dict): return any(cost_dependency(v) for v in value.values())
    if isinstance(value,list): return any(cost_dependency(v) for v in value)
    return isinstance(value,str) and value in DEPENDENT


def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    inventory = json.loads((OUT/'readmes.json').read_text())
    cloud = {s:r['rows'] for s,r in inventory.items() if r['rows']>300000}
    receipts = {}
    for split in ('train','public'):
        source=ROOT/f'artifacts/runs/{split}_r4x10'
        target=ROOT/f'artifacts/runs/{split}_r4x10_t16'
        if target.exists(): raise ValueError(f'Refusing to overwrite existing replay: {target}')
        # No handwritten profile overrides, and no canon rewrites for identity operations.
        for shop,inv in inventory.items():
            if inv['split'] != ('train' if split=='train' else 'public_test'): continue
            profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
            if any(profile.conventions.model_dump().values()):
                raise ValueError('New profiles detected: use a full canonical rebuild and replay')
            manifest=json.loads((ROOT/f'artifacts/canon/{shop}/manifest.json').read_text())
            if manifest.get('diagnostics',{}).get('conventions'): raise ValueError('Conventions already applied')
            for warning in manifest.get('diagnostics',{}).get('warnings',[]):
                if warning.get('kind')=='skipped_table' and "Invalid value" in warning.get('message',''):
                    raise ValueError('Datetime-assignment fix requires rebuilding this shop first')
        specs=read(source/'specs.jsonl'); executions=read(source/'exec.jsonl')
        assert len(executions)==len(specs) and {r['id'] for r in executions}=={r['id'] for r in specs}
        affected={r['id'] for r in specs if cost_dependency(r.get('spec',{}))}
        affected.update(r['id'] for r in executions if cost_dependency(r.get('spec',{})))
        retained=[]
        for row in executions:
            if row['id'] in affected: continue
            row.setdefault('quality',{}).update(convention_dependency=False,conventions_applied=[])
            retained.append(row)
        target.mkdir()
        for name in ('run.json','specs.jsonl'): shutil.copyfile(source/name,target/name)
        write(target/'exec.jsonl',retained)
        receipts[split]=dict(source=str(source),target=str(target),specs_sha256=digest(source/'specs.jsonl'),
            baseline_exec_sha256=digest(source/'exec.jsonl'),samples=len(specs),reexecuted=len(affected),reused=len(retained),
            reused_result_sha256=hashlib.sha256(json.dumps([(r['id'],r['result']) for r in retained],sort_keys=True).encode()).hexdigest())
    (OUT/'replay_plan.json').write_text(json.dumps(dict(runs=receipts,cloud_rebuilds=cloud,local_rebuilds=[],
        compatibility='Absent conventions are identity operations; the datetime assignment fix has no previously skipped small tables. Existing legacy snapshots are reused. New profiles require full rebuilds. Only COGS and its dependent measures change on legacy snapshots.'),indent=2)+'\n')
    files=[p for pkg in ('canon','engine','nlu','pipeline','io') for p in sorted((ROOT/pkg).glob('*.py'))]
    (OUT/'source_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):digest(p) for p in files},indent=2)+'\n')


def main():
    prepare()
    started=time.monotonic()
    for split in ('train','public'):
        target=ROOT/f'artifacts/runs/{split}_r4x10_t16'
        common=['-m','pipeline.run','--split',split,'--run-dir',str(target),'--n','10','--workers','1','--thinking','off','--max-tokens','2048']
        if split=='train': common+=['--leave-shop-out']
        for stage in ('exec','vote'):
            args=[sys.executable,*common,'--stage',stage]
            if stage=='vote' and split=='public': args+=['--calibration',str(ROOT/'artifacts/runs/train_r4x10_t16/calib.json')]
            with (OUT/f'{split}_{stage}.log').open('w') as log: subprocess.run(args,check=True,stdout=log,stderr=subprocess.STDOUT)
        if split=='train':
            with (OUT/'calibrate.log').open('w') as log:
                subprocess.run([sys.executable,'-m','pipeline.calibrate','--run-dir',str(target)],check=True,stdout=log,stderr=subprocess.STDOUT)
    (OUT/'replay_elapsed.json').write_text(json.dumps(dict(elapsed_s=time.monotonic()-started))+'\n')


if __name__=='__main__': main()
