#!/usr/bin/env python3
"""Rebuild canonical inputs sequentially under a strict inventory row ceiling."""
import argparse
import gc
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canon.builder import build_shop
from canon.profile import Profile
from scripts.common import ROOT, DATA_ROOT


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--split',choices=['train','dev','all'],default='train')
    p.add_argument('--out',type=Path,default=ROOT/'artifacts/task10/rebuild.json')
    p.add_argument('--audit',type=Path,default=ROOT/'artifacts/task10/audit_before.json')
    args=p.parse_args()
    report=json.loads(args.out.read_text()) if args.out.exists() else []
    completed={r['shop'] for r in report if r['status']=='rebuilt'}
    affected={r['shop'] for r in json.loads(args.audit.read_text()) if r['flags']}
    # Audit candidates include isolated scale discrepancies and low/fractional
    # money, so a healthy median alone cannot hide an affected shop.
    for folder in sorted((ROOT/'artifacts/canon').iterdir()):
        if not (folder/'manifest.json').exists():continue
        inv=json.loads((ROOT/f'artifacts/inventory/{folder.name}.json').read_text())
        is_train=inv['split']=='train'
        if args.split!='all' and is_train != (args.split=='train'):continue
        rows=sum(s['n_rows'] for s in inv['sources'])
        if folder.name in completed: continue
        if rows>300000:
            report.append(dict(shop=folder.name,raw_rows=rows,status='skipped'));print(f'SKIP {folder.name}: {rows}',flush=True);continue
        if folder.name not in affected: continue
        print(f'BUILD {folder.name}: {rows}',flush=True)
        profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{folder.name}.json').read_text())
        try:
            tables,d=build_shop(profile,DATA_ROOT/inv['split']/'data'/folder.name,folder)
            report.append(dict(shop=folder.name,raw_rows=rows,status='rebuilt',warnings=d['warnings']))
            del tables,d
        except Exception as exc:
            report.append(dict(shop=folder.name,raw_rows=rows,status='failed',error=str(exc)))
            print(f'FAILED {folder.name}: {exc}',flush=True)
        args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        gc.collect()
    args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
