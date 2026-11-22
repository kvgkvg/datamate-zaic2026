#!/usr/bin/env python3
"""Rebuild a fresh marimo cloud sandbox for DataMate in one go.

Env: MARIMO_URL, MARIMO_TOKEN (new sandbox), GH_TOKEN (read access to the private repo).
Usage (from datamate/):
  python scripts/cloud_bootstrap.py setup     # vllm + models + code + start server (detached)
  python scripts/cloud_bootstrap.py data      # push train/ and public_test/ (slow uplink, ~1 h)
  python scripts/cloud_bootstrap.py artifacts # push local profiler/inventory artifacts (small)
  python scripts/cloud_bootstrap.py status
Nothing secret is written to disk on the cloud: the GitHub token is passed via env to one
git command and the remote URL is reset afterwards.
"""
import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts import cloud  # noqa: E402

W = "/marimo/work"
REPO = "https://github.com/kvgkvg/datamate-zaic2026.git"
MODELS = ["Qwen/Qwen3-14B", "Qwen/Qwen3-8B"]

START_VLLM = f"""#!/bin/bash
cd {W}
export VLLM_USE_FLASHINFER_SAMPLER=0
until [ -f {W}/models/.done_Qwen3-14B ]; do sleep 20; done
exec vllm serve {W}/models/Qwen3-14B --served-model-name qwen3-14b --port 8000 \\
  --max-model-len 32768 --gpu-memory-utilization 0.90 --enable-prefix-caching \\
  --max-num-seqs 128 --reasoning-parser qwen3 > {W}/vllm_server.log 2>&1
"""

SETUP = f"""#!/bin/bash
set -x
mkdir -p {W}/models {W}/zaic
cd {W}
uv pip install --system vllm rapidfuzz unidecode pyarrow rank_bm25 hf_transfer huggingface_hub > {W}/setup_pip.log 2>&1
echo PIP_DONE >> {W}/setup_pip.log
export HF_HUB_ENABLE_HF_TRANSFER=1
for m in {' '.join(MODELS)}; do
  b=$(basename $m); hf download $m --local-dir models/$b >> {W}/dl.log 2>&1 && touch models/.done_$b
done
"""


def launch(script_name, body):
    cloud.run(f"""import subprocess
open({W + '/' + script_name!r},'w').write({body!r})
subprocess.Popen(['setsid','nohup','bash',{W + '/' + script_name!r}],stdout=subprocess.DEVNULL,
                 stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL,start_new_session=True)
print('launched', {script_name!r})""")


def setup():
    gh = os.environ["GH_TOKEN"]
    cloud.run(f"""import subprocess,os
os.makedirs({W + '/zaic'!r},exist_ok=True)
env=dict(os.environ,GHT={gh!r},GIT_TERMINAL_PROMPT='0')
open('/tmp/ap.sh','w').write('#!/bin/sh\\ncase "$1" in Username*) echo x-access-token;; *) echo "$GHT";; esac\\n')
os.chmod('/tmp/ap.sh',0o700); env['GIT_ASKPASS']='/tmp/ap.sh'
d={W + '/zaic/datamate'!r}
if os.path.isdir(d+'/.git'): cmd=['git','-C',d,'pull','-q']
elif os.path.isdir(d) and os.listdir(d):  # non-empty dir without .git: adopt it as a checkout
    cmd=['bash','-c',f"rm -rf /tmp/dmclone && git clone -q {REPO} /tmp/dmclone && mv /tmp/dmclone/.git {{d}}/ && git -C {{d}} reset -q --hard origin/main"]
else: cmd=['git','clone','-q',{REPO!r},d]
r=subprocess.run(cmd,env=env,capture_output=True,text=True); os.remove('/tmp/ap.sh')
print('git', r.returncode, r.stderr[-300:])""")
    launch("setup.sh", SETUP)
    launch("start_vllm.sh", START_VLLM)


def data():
    """Download competition data from the private draft release `data-v1` (fast path, ~10 s)."""
    import json, subprocess
    gh = os.environ["GH_TOKEN"]
    rel = json.loads(subprocess.run(
        ["curl", "-s", "-H", f"Authorization: Bearer {gh}",
         "https://api.github.com/repos/kvgkvg/datamate-zaic2026/releases"],
        capture_output=True, text=True, check=True).stdout)
    assets = {a["name"]: a["id"] for r in rel if r["tag_name"] == "data-v1" for a in r["assets"]}
    cloud.run(f"""import subprocess,os
os.makedirs('{W}/dl',exist_ok=True)
for n,a in {assets!r}.items():
    subprocess.run(['curl','-sL','-o',f'{W}/dl/'+n,'-H','Authorization: Bearer {gh}','-H','Accept: application/octet-stream',
                    f'https://api.github.com/repos/kvgkvg/datamate-zaic2026/releases/assets/'+str(a)],check=True)
    subprocess.run(['tar','-xzf',f'{W}/dl/'+n,'-C','{W}/zaic'],check=True)
print(sorted(os.listdir('{W}/zaic')))""")


def artifacts():
    here = Path(__file__).resolve().parents[1] / "artifacts"
    for sub in ("inventory", "profiles", "profiler"):
        if (here / sub).exists():
            cloud.push(str(here / sub), f"{W}/zaic/datamate/artifacts")


BUILD_ALL = f"""#!/bin/bash
until grep -q PIP_DONE {W}/setup_pip.log 2>/dev/null; do sleep 10; done
cd {W}/zaic/datamate
rm -rf artifacts/buildlogs; mkdir -p artifacts/buildlogs
ls artifacts/profiles | grep -E '^(biz|dev)_[0-9]+\\.json$' | sed 's/.json//' > {W}/shops.txt
cat {W}/shops.txt | xargs -P 8 -I{{}} bash -c 'python -m canon.run stage build --shops {{}} > artifacts/buildlogs/{{}}.build.log 2>&1; python -m canon.run stage validate --shops {{}} > artifacts/buildlogs/{{}}.validate.log 2>&1; echo "{{}} $?" >> artifacts/buildlogs/status.txt'
echo ALL_DONE >> artifacts/buildlogs/status.txt
"""


def profiles():
    """Push local LLM profiles (small) so the cloud can build canonical tables."""
    import shutil, tempfile
    here = Path(__file__).resolve().parents[1] / "artifacts"
    tmp = Path(tempfile.mkdtemp())
    shutil.copytree(here / "profiles", tmp / "profiles")
    cloud.push(str(tmp / "profiles"), f"{W}/zaic/datamate/artifacts")
    if (here / "inventory").exists():
        shutil.copytree(here / "inventory", tmp / "inventory")
        cloud.push(str(tmp / "inventory"), f"{W}/zaic/datamate/artifacts")


def build():
    launch("build_all.sh", BUILD_ALL)


def full():
    """New sandbox -> code, vLLM+models (background), data, profiles, canonical build (background)."""
    setup(); data(); profiles(); build()


def status():
    cloud.sh(f"tail -n 2 {W}/setup_pip.log; ls {W}/models; tail -c 300 {W}/dl.log; "
             f"curl -s localhost:8000/v1/models | head -c 80; echo; ls {W}/zaic; free -g | head -2; "
             f"nvidia-smi --query-gpu=name,memory.used --format=csv,noheader")


if __name__ == "__main__":
    {"setup": setup, "data": data, "artifacts": artifacts, "profiles": profiles, "build": build, "full": full, "status": status}[sys.argv[1]]()
