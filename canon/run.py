"""Stage CLI: prepare offline, optionally launch detached, explicitly collect."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from canon.builder import build_shop, load_tables
from canon.profile import Profile, upgrade_sales, invalid_mapping_tables
from canon.profiler import collect_stage, load_profile, prepare_stage, save_profile
from canon.validate import validate, write_report
from llm import batch
from scripts.common import DATA_ROOT, ROOT
from scripts.inventory import load_inventory, read_shop


def shop_folder(data_root, inventory):
    return Path(data_root) / inventory['split'] / 'data' / inventory['shop']


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    stage = sub.add_parser('stage')
    stage.add_argument('stage', choices=['A', 'B', 'C', 'F', 'build', 'validate', 'repair'])
    stage.add_argument('--shops', default='all', help='all or comma-separated inventory shop IDs')
    stage.add_argument('--artifacts', type=Path, default=ROOT / 'artifacts')
    stage.add_argument('--data-root', type=Path, default=DATA_ROOT)
    stage.add_argument('--only-affected', action='store_true', help='B/C: upgrade flat profiles and prepare only pending tables')
    stage.add_argument('--only-invalid', action='store_true', help='B: prepare only tables with invalid canonical mapping fields')
    stage.add_argument('--cloud-data-verification', action='store_true', help='Cloud only: permit full data gates above 300k rows')
    stage.add_argument('--convention-sections', help='F collection: comma-separated train-selected sections, or none')
    stage.add_argument('--inventory-only', action='store_true', help='C/F: cached column samples only; omit for actual rows/full values')
    stage.add_argument('--launch', action='store_true', help='Explicit network action: push and launch detached')
    stage.add_argument('--collect', action='store_true', help='Ingest local responses.jsonl without network')
    stage.add_argument('--pull', action='store_true', help='Explicit network action: pull the launched job before collection')
    stage.add_argument('--remote-dir', default='/marimo/work/shop_profiler')
    stage.add_argument('--concurrency', type=int, default=64)
    args = parser.parse_args(argv)
    if args.convention_sections is not None:
        from canon.convention_io import SECTIONS
        enabled = [] if args.convention_sections == 'none' else args.convention_sections.split(',')
        if args.stage != 'F' or not args.collect or set(enabled) - set(SECTIONS):
            parser.error('--convention-sections requires F --collect and valid section names or none')
    if args.only_affected and args.stage not in ('B', 'C'):
        parser.error('--only-affected requires B or C')
    if args.only_invalid and (args.stage != 'B' or args.only_affected):
        parser.error('--only-invalid requires B and cannot combine with --only-affected')
    if args.launch and args.collect or args.pull and not args.collect:
        parser.error('--launch and --collect are exclusive; --pull requires --collect')
    if args.stage in ('build', 'validate') and (args.collect or args.launch):
        parser.error('build/validate are local stages without launch/collect')
    paths = sorted((args.artifacts / 'inventory').glob('*.json'))
    inventories = {}
    wanted = None if args.shops == 'all' else set(args.shops.split(','))
    for path in paths:
        if path.stem == 'verification' or wanted is not None and path.stem not in wanted:
            continue
        inventory = load_inventory(path)
        inventories[inventory['shop']] = inventory
    if not inventories or wanted is not None and wanted != set(inventories):
        parser.error('No inventories or missing requested shops')
    profiles_dir = args.artifacts / 'profiles'
    profiles = {shop: load_profile(profiles_dir / f'{shop}.json') if (profiles_dir / f'{shop}.json').exists() else Profile(shop=shop)
                for shop in inventories}
    changed = sum(len(upgrade_sales(p)) for p in profiles.values())
    if not args.collect:
        for shop, profile in profiles.items():
            save_profile(profile, profiles_dir / f'{shop}.json')
    print(f'Reclassified {changed} tables to sales')
    directory = args.artifacts / 'profiler' / (args.stage + ('_invalid' if args.only_invalid else '_affected' if args.only_affected else ''))
    requests_path, responses_path = directory / 'requests.jsonl', directory / 'responses.jsonl'
    if args.collect:
        if args.pull:
            job = json.loads(responses_path.with_suffix('.job.json').read_text())
            batch.collect(job['remote_out'], responses_path)
        updated = collect_stage(requests_path, responses_path, profiles, inventories, data_root=args.data_root,
                                max_data_rows=None if args.cloud_data_verification else 300000)
        for shop, profile in updated.items():
            if args.stage == 'F':
                from canon.profile import Conventions
                if args.convention_sections is not None:
                    for section in Conventions.model_fields:
                        if section not in enabled:
                            if getattr(profile.conventions, section):
                                profile.convention_decisions.append(dict(section=section, accepted=False, reason='disabled by train-selected section policy'))
                            setattr(profile.conventions, section, getattr(Conventions(), section))
                from canon.evidence import write_gate_report
                write_gate_report(profile, profiles_dir / f'{shop}.conventions.md')
            save_profile(profile, profiles_dir / f'{shop}.json')
        if args.stage == 'repair':
            failed = False
            for shop, profile in updated.items():
                tables, diagnostics = build_shop(profile, shop_folder(args.data_root, inventories[shop]), args.artifacts / 'canon' / shop)
                save_profile(profile, profiles_dir / f'{shop}.json')
                report = validate(profile, tables, diagnostics)
                write_report(report, profiles_dir / f'{shop}.report.md')
                failed |= not report['passed']
            if failed:
                raise SystemExit('Validation still fails after the single repair round; inspect reports.')
        print(f'Collected {args.stage}: {len(inventories)} shops')
    elif args.stage in ('build', 'validate'):
        failed = False
        for shop, profile in profiles.items():
            destination = args.artifacts / 'canon' / shop
            try:
                if args.stage == 'build':
                    tables, diagnostics = build_shop(profile, shop_folder(args.data_root, inventories[shop]), destination)
                    save_profile(profile, profiles_dir / f'{shop}.json')
                else:
                    tables, diagnostics = load_tables(destination)
                report = validate(profile, tables, diagnostics)
            except (ValueError, FileNotFoundError) as exc:
                report = dict(shop=shop, passed=False, repair_rounds=profile.repair_rounds,
                              duplicate_lines_removed=0, checks=[dict(name='fatal_sales_data', table=None,
                              matched=0, total=1, ratio=0, threshold=1, strict=False, passed=False,
                              examples=[dict(error=str(exc))])])
                write_report(report, profiles_dir / f'{shop}.report.md')
                print(f'{shop}: build/validate failed: {exc}')
                failed = True
                continue
            write_report(report, profiles_dir / f'{shop}.report.md')
            print(f'{shop}: passed={report["passed"]}, tables={len(tables)}, duplicates={report["duplicate_lines_removed"]}')
            failed |= not report['passed']
        if failed:
            raise SystemExit('Validation failures recorded; prepare stage repair.')
    else:
        frames = None
        if args.stage == 'F' and not args.inventory_only:
            # Bounded real rows preserve cell relationships without loading a
            # whole shop, including large shops reserved for cloud rebuilds.
            frames = lambda shop: read_shop(shop_folder(args.data_root,inventories[shop]),
                max_rows=max(100, max((s.header_row or 1 for t in profiles[shop].tables for s in t.sources),default=1)+5))
        elif args.stage == 'C' and not args.inventory_only:
            # prepare_stage consumes and releases one shop at a time.
            frames = lambda shop: read_shop(shop_folder(args.data_root, inventories[shop]))
        elif args.stage == 'B':
            frames = {}
            for shop, inventory in inventories.items():
                invalid = invalid_mapping_tables(profiles[shop]) if args.only_invalid else set()
                detected = {s['name']: s.get('reader', {}).get('header_row') for s in inventory['sources']}
                needs_headers = any(s.header_row is not None and s.header_row != detected[s.name]
                                    for table in profiles[shop].tables
                                    if not args.only_affected or table.name in profiles[shop].affected_b
                                    if not args.only_invalid or table.name in invalid
                                    for s in table.sources)
                if needs_headers:
                    frames[shop] = read_shop(shop_folder(args.data_root, inventory))
        reports = None
        if args.stage == 'repair':
            reports = {shop: json.loads((profiles_dir / f'{shop}.report.json').read_text()) for shop in inventories}
        prepare_stage(args.stage, inventories, profiles, directory, frames=frames, reports=reports,
                      only_affected=args.only_affected, only_invalid=args.only_invalid)
        if args.launch:
            if not requests_path.read_text().strip():
                print('No failing shops; no repair batch needed.')
                return
            print(json.dumps(batch.run_cloud_batch(requests_path, responses_path,
                             f'{args.remote_dir}/{directory.name}_{int(__import__("time").time())}', args.concurrency), indent=2))
        else:
            print(f'Prepared {requests_path}; upload directory: {directory / "batch"}')


if __name__ == '__main__':
    main()
