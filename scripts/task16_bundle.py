"""Package only TASK 16 changes without writing the workspace Git directory."""
from pathlib import Path
import shutil
import subprocess
import tempfile
from scripts.common import ROOT

OUT=ROOT/'artifacts/task16'
NEW=['canon/conventions.py','engine/conventions.py','scripts/task16_audit.py',
     'scripts/task16_replay.py','scripts/task16_report.py','scripts/task16_bundle.py',
     'tests/test_task16.py','docs/TASK_16_convention_audit.md','docs/TASK_16_results.md']
NEW += ['tests/test_00_data_boundary.py']
NEW += ['scripts/task16_compatibility.py']


def run(args,**kwargs):
    result=subprocess.run(args,capture_output=True,text=True,**kwargs)
    if result.returncode: raise RuntimeError(result.stdout+result.stderr)
    return result.stdout


def main():
    base=run(['git','rev-parse','HEAD'],cwd=ROOT).strip()
    changed=run(['git','diff','--name-only'],cwd=ROOT).splitlines()
    allowed={'canon/builder.py','canon/derive.py','canon/money.py','canon/profile.py','canon/profiler.py','canon/run.py',
             'engine/core.py','engine/measures.py','engine/query.py','engine/vector.py','pipeline/calibrate.py',
             'pipeline/quality.py','pipeline/vote.py','io/raw_reader.py','tests/test_engine_measures.py','tests/test_foundation.py','tests/test_pot.py'}
    unexpected=set(changed)-allowed-set(NEW)
    if unexpected:raise ValueError(f'Refusing unrelated changes: {unexpected}')
    paths=sorted(set(changed)|set(NEW))
    with tempfile.TemporaryDirectory(prefix='task16-delivery-') as directory:
        checkout=Path(directory)/'checkout'
        run(['git','clone','--no-hardlinks','--no-checkout',str(ROOT),str(checkout)])
        run(['git','checkout','-b','task16/readme-conventions',base],cwd=checkout)
        for name in paths:
            destination=checkout/name;destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,destination)
        run(['git','add','--',*paths],cwd=checkout)
        run(['git','diff','--cached','--check'],cwd=checkout)
        run(['git','-c','user.name=Codex','-c','user.email=codex@local','commit','-m','feat: model README conventions in profiles and execution'],cwd=checkout)
        commit=run(['git','rev-parse','HEAD'],cwd=checkout).strip()
        bundle=OUT/'task16.bundle'
        if bundle.exists():bundle.unlink()
        run(['git','bundle','create',str(bundle),'HEAD','^'+base],cwd=checkout)
        verification=subprocess.run(['git','bundle','verify',str(bundle)],cwd=checkout,check=True,capture_output=True,text=True)
        (OUT/'commit.txt').write_text(f'base {base}\ncommit {commit}\nbranch task16/readme-conventions\n'+verification.stdout+verification.stderr)
        (OUT/'bundle_files.txt').write_text('\n'.join(paths)+'\n')
    print(f'Created {bundle}; commit {commit}')


if __name__=='__main__':main()
