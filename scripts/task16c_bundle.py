"""Package Task 16c in a temporary writable clone; never write workspace .git."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from scripts.common import ROOT

OUT=ROOT/'artifacts/task16c'
FILES=['canon/builder.py','canon/convention_io.py','canon/conventions.py','canon/evidence.py',
       'canon/profile.py','canon/profiler.py','canon/run.py','canon/validate.py',
       'tests/test_task16.py','tests/test_task16b.py','tests/test_task16c.py',
       'scripts/task16c_experiment.py','scripts/task16c_prepare.py','scripts/task16c_report.py',
       'scripts/task16c_bundle.py','docs/TASK_16c_results.md']
SUMMARIES=['diagnosis.json','ablation_results.json','gate_results.json','selection.json','section_policy.json',
           'verification.json','cloud_preparation.json','biz_127_traceback.txt','active_before.json',
           'profile_base_comparison.json','profile_confidence_comparison.json','requests_verification.json','strict_evidence_audit.json','reference_repair_audit.json','ablation_integrity.json','bug_verification.json',
           'diagnose_elapsed.json','gate_elapsed.json','select_elapsed.json','gate_results_before_revenue_check.json']


def run(args, cwd=ROOT):
    result=subprocess.run(args,cwd=cwd,capture_output=True,text=True,env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})
    if result.returncode:raise RuntimeError(result.stdout+result.stderr)
    return result.stdout+result.stderr


def main():
    base=run(['git','rev-parse','0762aff']).strip();head=run(['git','rev-parse','HEAD']).strip()
    changed=set(run(['git','diff','--name-only']).splitlines())
    if changed-set(FILES):raise ValueError(f'Unexpected changes: {changed-set(FILES)}')
    paths=FILES+[f'artifacts/task16c/{name}' for name in SUMMARIES]
    with tempfile.TemporaryDirectory(prefix='task16c-delivery-') as directory:
        checkout=Path(directory)/'checkout'
        run(['git','clone','--no-hardlinks','--no-checkout',str(ROOT),str(checkout)])
        run(['git','checkout','-b','task16c/evidence-gates',head],checkout)
        for name in paths:
            destination=checkout/name;destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,destination)
        run(['git','add','-f','--',*paths],checkout)
        run(['git','diff','--cached','--check'],checkout)
        run(['git','-c','user.name=Codex','-c','user.email=codex@local','commit','-m','fix: gate conventions on README evidence and measured data'],checkout)
        commit=run(['git','rev-parse','HEAD'],checkout).strip()
        bundle=OUT/'task16c.bundle';bundle.unlink(missing_ok=True)
        run(['git','bundle','create',str(bundle),'HEAD','^'+base],checkout)
        verification=run(['git','bundle','verify',str(bundle)],checkout)
        (OUT/'commit.txt').write_text(f'base {base}\ncheckout_head {head}\ncommit {commit}\nbranch task16c/evidence-gates\n'+verification)
        (OUT/'bundle_files.txt').write_text('\n'.join(paths)+'\n')
    print(f'Created {bundle}; commit {commit}')

if __name__=='__main__':main()
