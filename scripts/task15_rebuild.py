"""Sequential bounded rebuild, each shop in a fresh process to release all RAM."""
import gc
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from scripts.common import ROOT, DATA_ROOT

OUT = ROOT/'artifacts/task15'

def source_hash():
    return hashlib.sha256(b''.join(p.read_bytes() for p in sorted((ROOT/'canon').glob('*.py')))).hexdigest()


def one(shop):
    from canon.builder import build_shop
    from canon.profile import Profile
    inv = json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
    profile = Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
    identity = source_hash()
    started = time.monotonic()
    tables, diagnostics = build_shop(profile, DATA_ROOT/inv['split']/'data'/shop, ROOT/'artifacts/canon'/shop)
    result = dict(shop=shop,status='rebuilt',source_hash=identity,elapsed_s=time.monotonic()-started,
                  table_rows={k:len(v) for k,v in tables.items()},diagnostics=diagnostics)
    (OUT/f'rebuild_{shop}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str)+'\n')


def main():
    if len(sys.argv)>1:
        one(sys.argv[1]); return
    baseline = json.loads((OUT/'before.json').read_text())
    for shop, row in sorted(baseline.items()):
        if row['raw_rows']>300000:
            (OUT/f'rebuild_{shop}.json').write_text(json.dumps(dict(shop=shop,status='cloud_required',raw_rows=row['raw_rows'])))
            continue
        cached = OUT/f'rebuild_{shop}.json'
        if cached.exists() and json.loads(cached.read_text()).get('source_hash') == source_hash(): continue
        print('BUILD',shop,row['raw_rows'],flush=True)
        subprocess.run([sys.executable,'-m','scripts.task15_rebuild',shop],check=True)
    reports=[json.loads(p.read_text()) for p in sorted(OUT.glob('rebuild_*.json'))]
    (OUT/'rebuild.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__': main()
