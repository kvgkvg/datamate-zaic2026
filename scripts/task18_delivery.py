"""Commit Task 18 on main in a writable clone, push, and preserve a bundle."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from scripts.common import ROOT

FILES = ['engine/query.py','engine/repair.py','nlu/integration.py','pipeline/prompt.py',
         'scripts/task18_cloud.py','scripts/task18_delivery.py','scripts/task18_replay.py',
         'scripts/task18_report.py','scripts/task18_taxonomy.py','tests/test_task18.py',
         'docs/TASK_18_results.md','docs/TASK_18_metrics.json']


def command(args,cwd=ROOT,env=None,check=True):
    result = subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True)
    if check and result.returncode: raise RuntimeError(result.stdout+result.stderr)
    return result


def main():
    out = ROOT/'artifacts/task18';out.mkdir(parents=True,exist_ok=True)
    head = command(['git','rev-parse','HEAD']).stdout.strip()
    changed = set(command(['git','diff','--name-only']).stdout.splitlines())
    if changed-set(FILES): raise ValueError('Unexpected tracked changes: '+str(changed-set(FILES)))
    remote = command(['git','remote','get-url','origin']).stdout.strip()
    directory = Path(tempfile.mkdtemp(prefix='datamate-task18-delivery-'))
    checkout = directory/'checkout'
    command(['git','clone','--no-hardlinks','--no-checkout',str(ROOT),str(checkout)])
    command(['git','checkout','-B','main',head],checkout)
    for name in FILES:
        destination = checkout/name;destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,destination)
    command(['git','add','--',*FILES],checkout)
    command(['git','diff','--cached','--check'],checkout)
    command(['git','-c','user.name=Codex','-c','user.email=codex@local','commit','-m',
             'feat: add explicit collection and group reductions with cached LOSO proof'],checkout)
    commit = command(['git','rev-parse','HEAD'],checkout).stdout.strip()
    # Preserve the completed commit before trying the network.
    bundle = out/'task18.bundle'
    command(['git','bundle','create',str(bundle),'main','^'+head],checkout)
    verification = command(['git','bundle','verify',str(bundle)],checkout)
    command(['git','remote','set-url','origin',remote],checkout)
    env = dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0')
    # Never print credentials or embed them in remote URLs or helper contents.
    envfile = ROOT/'.env'
    if envfile.exists():
        for line in envfile.read_text().splitlines():
            if line.startswith('GH_TOKEN='): env.setdefault('GH_TOKEN',line.split('=',1)[1].strip().strip('\"\''))
    helper = directory/'askpass.sh'
    helper.write_text('#!/bin/sh\ncase "$1" in *Username*) echo x-access-token;; *) printf "%s\\n" "$GH_TOKEN";; esac\n')
    helper.chmod(0o700);env['GIT_ASKPASS']=str(helper)
    try:
        push = command(['git','push','origin','main'],checkout,env,check=False)
        remote_verified = False
        if push.returncode == 0:
            check = command(['git','ls-remote','origin','refs/heads/main'],checkout,env)
            if check.stdout.split()[0] != commit: raise ValueError('Remote main verification failed')
            remote_verified = True
    finally:
        helper.unlink(missing_ok=True)
    receipt = (f'base {head}\ncommit {commit}\nbranch main\ncheckout {checkout}\n'
               f'push_returncode {push.returncode}\n'+push.stdout+push.stderr+
               verification.stdout+verification.stderr)
    if remote_verified:
        receipt += 'remote_main_verified true\n'
    (out/'commit.txt').write_text(receipt)
    print(receipt)


if __name__=='__main__': main()
