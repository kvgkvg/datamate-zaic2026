#!/usr/bin/env python3
"""Input-only order-date coverage and bounded sequential rebuilds for TASK 11."""
import argparse
import gc
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from scripts.common import ROOT, DATA_ROOT

OUT = ROOT / 'artifacts/task11'


def coverage():
    rows = []
    for path in sorted((ROOT/'artifacts/canon').glob('*/manifest.json')):
        manifest = json.loads(path.read_text())
        table = path.parent / manifest['tables']['orders']
        frame = pd.read_parquet(table) if table.suffix == '.parquet' else pd.read_pickle(table)
        inventory = json.loads((ROOT/f'artifacts/inventory/{path.parent.name}.json').read_text())
        rows.append(dict(shop=path.parent.name, orders=len(frame),
                         dated=int(frame.order_date.notna().sum()) if 'order_date' in frame else 0,
                         raw_rows=sum(s['n_rows'] for s in inventory['sources'])))
    return rows


def rebuild():
    from canon.builder import build_shop
    from canon.profile import Profile
    before = json.loads((OUT/'coverage_before.json').read_text())
    report = []
    for row in before:
        if row['raw_rows'] > 300000:
            report.append(dict(**row, status='cloud_required')); continue
        if row['orders'] == row['dated']: continue
        shop = row['shop']
        print(f"BUILD {shop}: {row['raw_rows']} raw rows", flush=True)
        inv = json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
        profile = Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        tables, diagnostics = build_shop(profile, DATA_ROOT/inv['split']/'data'/shop, ROOT/'artifacts/canon'/shop)
        report.append(dict(shop=shop, status='rebuilt', warnings=diagnostics['warnings'],
                           exclusions=[m for m in diagnostics['parse'] if 'excluded_export_rows' in m]))
        (OUT/'rebuild.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
        del tables, diagnostics, profile
        gc.collect()
    (OUT/'rebuild.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['before','after','rebuild'])
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.action == 'rebuild': rebuild()
    else:
        path = OUT/f'coverage_{args.action}.json'
        if args.action == 'before' and path.exists(): raise SystemExit('Baseline already captured')
        path.write_text(json.dumps(coverage(), indent=2)+'\n')


if __name__ == '__main__': main()
