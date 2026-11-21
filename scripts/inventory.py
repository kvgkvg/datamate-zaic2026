#!/usr/bin/env python3
"""Profile every raw source; never reads questions or reference answers."""
from __future__ import annotations

import importlib.util
import base64
import lzma
import json
from pathlib import Path
import re
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.common import ROOT, shops

# stdlib io owns the name `io`; load our specified io/raw_reader.py explicitly.
spec = importlib.util.spec_from_file_location('datamate_raw_reader', ROOT / 'io/raw_reader.py')
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
read_shop = reader.read_shop

DATE_TEXT = re.compile(r'^(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,2}\s+thg\s+\d{1,2}\s+\d{4})(?:[ T].*)?$', re.I)
CODE_TEXT = re.compile(r'^(?:[A-Za-z]{1,10}[-_]?[0-9][A-Za-z0-9_-]*|0\d{4,}|\d{10,15})$')
MONEY_TEXT = re.compile(r'(?:[₫đ$€£]|\bvnd\b|\d[kK]$|\dtr\d*$|\d[.,]\d{3}(?:[.,]|$))', re.I)
MONEY_VALUE = re.compile(r'^[+\-]?(?:[₫đ$€£]\s*)?\d[\d\s.,]*(?:(?:[₫đ$€£]|vnd)|(?:k|tr)(?:\d+)?)?$', re.I)
NUMERIC_TEXT = re.compile(r'^[+\-]?(?:\d[\d\s.,]*|[.,]\d+)(?:[eE][+\-]?\d+)?$')
FIELDS = ['non_null_ratio', 'n_distinct', 'top15_value_ids', 'top15_counts',
          'example_value_ids', 'guessed_kind', 'parse_success_ratio']


def guess_kind(values):
    """Value-only hints, not normalization or a solver parsing contract.

    Ratios use all nonempty cells (frequency weighted). Date serials and bare
    monetary integers remain ambiguous; explicit date/currency syntax wins.
    """
    if values.empty:
        return 'text', 0.0
    counts = values.value_counts()
    total = int(counts.sum())
    votes = dict.fromkeys(('date', 'money', 'int', 'float', 'code', 'text'), 0)
    for value, count in counts.items():
        text = value.strip()
        if DATE_TEXT.fullmatch(text):
            # Validate standard textual dates, reject impossible dates.
            from datetime import datetime
            normalized = re.sub(r'\s+thg\s+', '/', text, flags=re.I)
            normalized = re.sub(r'/(\d{1,2})\s+(\d{4})$', r'/\1/\2', normalized)
            head = re.split('[ T]', normalized)[0]
            valid = False
            for fmt in ('%Y-%m-%d', '%Y/%m/%d', '%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y'):
                try:
                    datetime.strptime(head, fmt)
                    valid = True
                    break
                except ValueError:
                    pass
            kind = 'date' if valid else 'text'
        elif CODE_TEXT.fullmatch(text):
            kind = 'code'
        elif MONEY_VALUE.fullmatch(text) and MONEY_TEXT.search(text):
            kind = 'money'
        elif re.fullmatch(r'[+\-]?\d+', text):
            kind = 'int'
        elif NUMERIC_TEXT.fullmatch(text):
            kind = 'float'
        else:
            kind = 'text'
        votes[kind] += int(count)
    kind = max(votes, key=votes.get)
    if kind == 'int' and votes['float'] and (votes['int'] + votes['float']) / total >= .8:
        kind = 'float'
        votes[kind] += votes['int']
    return kind, round(votes[kind] / total, 4)


def build_inventory(split, folder):
    frames = read_shop(folder)
    pool, value_ids = [], {}
    profiles, profile_ids = [], {}

    def intern(value):
        if value not in value_ids:
            value_ids[value] = len(pool)
            pool.append(value)
        return value_ids[value]

    result = {'shop': folder.name, 'split': split,
              'readme': '\n\n'.join(p.read_text(encoding='utf-8-sig') for p in sorted(folder.glob('*'))
                                    if p.is_file() and p.name.lower() == 'readme.md'),
              'profile_fields': FIELDS, 'values': pool, 'profiles': profiles, 'sources': []}
    for name, frame in frames.items():
        source = {'name': name, 'n_rows': len(frame), 'columns': list(frame.columns), 'column_profiles': [],
                  'reader': {k: v for k, v in frame.attrs.items() if k != 'original_columns'}}
        if frame.attrs.get('original_columns') != list(frame.columns):
            source['reader']['original_columns'] = frame.attrs.get('original_columns')
        for column in frame.columns:
            all_values = frame[column]
            present = all_values[all_values.str.strip().ne('')]
            top = present.value_counts().head(15)
            kind, ratio = guess_kind(present)
            profile = [round(len(present) / len(frame), 4) if len(frame) else 0.0,
                       int(present.nunique()), [intern(v) for v in top.index],
                       [int(n) for n in top.values],
                       [intern(v) for v in present.drop_duplicates().head(5)], kind, ratio]
            key = json.dumps(profile, ensure_ascii=False, separators=(',', ':'))
            if key not in profile_ids:
                profile_ids[key] = len(profiles)
                profiles.append(profile)
            source['column_profiles'].append(profile_ids[key])
        result['sources'].append(source)
    return result


def compact_inventory(result):
    """Keep small profiles readable; losslessly compress large shop payloads.

    Every statistic and the complete README remain inside the JSON. The source
    manifest stays readable. load_inventory is the profiler's decoding boundary.
    """
    raw = json.dumps(result, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    if len(raw) < 30_000:
        return result
    return {'shop': result['shop'], 'split': result['split'],
            'encoding': 'lzma+base64-json',
            'sources': [{'name': s['name'], 'n_rows': s['n_rows']} for s in result['sources']],
            'payload': base64.b64encode(lzma.compress(raw)).decode('ascii')}


def load_inventory(path):
    """Expand compact JSON into ordinary per-source/per-column dictionaries.

    The future profiler should select a source/column from this result before
    sending statistics to an LLM. This reads inventory only, never references.
    """
    result = json.loads(Path(path).read_text(encoding='utf-8'))
    if result.get('encoding') == 'lzma+base64-json':
        result = json.loads(lzma.decompress(base64.b64decode(result['payload'])))
    for source in result['sources']:
        stats = {}
        for column, index in zip(source['columns'], source.pop('column_profiles')):
            p = result['profiles'][index]
            stats[column] = dict(non_null_ratio=p[0], n_distinct=p[1],
                                 top15=[{'value': result['values'][v], 'count': n} for v, n in zip(p[2], p[3])],
                                 examples=[result['values'][v] for v in p[4]],
                                 guessed_kind=p[5], parse_success_ratio=p[6])
        source['column_stats'] = stats
    return {key: value for key, value in result.items()
            if key not in ('profiles', 'values', 'profile_fields')}


def main():
    started = perf_counter()
    destination = ROOT / 'artifacts/inventory'
    destination.mkdir(parents=True, exist_ok=True)
    summary = ['# Source inventory', '',
               'Header rows are 1-based. Empty cells are excluded from profiles; literal NA/error text is retained.', '',
               'JSON codec: source.column_profiles indexes profiles; profile_fields names each position; '
               'top/example value IDs index values. Counts and ratios cover the full source. '
               'Large JSON payloads use lossless lzma+base64; load_inventory() expands both formats.', '']
    failures, suspicious, sizes = [], [], []
    total_sources = total_rows = shop_count = 0
    for split, folder in shops():
        try:
            result = build_inventory(split, folder)
        except Exception as exc:
            failures.append({'shop': folder.name, 'error': str(exc)})
            print(f'FAIL {folder.name}: {exc}', flush=True)
            summary += [f'## {folder.name} ({split})', '', f'FAILED: {exc}', '']
            continue
        shop_count += 1
        serialized = json.dumps(compact_inventory(result), ensure_ascii=False, separators=(',', ':')) + '\n'
        path = destination / f'{folder.name}.json'
        path.write_text(serialized, encoding='utf-8')
        sizes.append({'shop': folder.name, 'bytes': len(serialized.encode('utf-8'))})
        summary += [f'## {folder.name} ({split})', '', '| Source | Rows | Header row | Columns |',
                    '|---|---:|---:|---|']
        for source in result['sources']:
            total_sources += 1
            total_rows += source['n_rows']
            metadata = source['reader']
            warnings = metadata['warnings']
            if warnings:
                suspicious.append({'shop': folder.name, 'source': source['name'], 'warnings': warnings})
            columns = ', '.join(source['columns']).replace('|', '\\|').replace('\n', ' ')
            name = source['name'].replace('|', '\\|')
            summary.append(f'| {name} | {source["n_rows"]} | {metadata["header_row"] or "—"} | {columns} |')
        summary += ['']
        print(f'{folder.name}: {len(result["sources"])} sources; {path.stat().st_size:,} bytes', flush=True)
    elapsed = perf_counter() - started
    report = {'shops_ok': shop_count, 'sources': total_sources, 'rows': total_rows, 'failures': failures,
              'suspicious_headers': suspicious, 'json_sizes': sizes, 'runtime_seconds': round(elapsed, 3)}
    summary += ['## Read failures', '', json.dumps(failures, ensure_ascii=False), '',
                '## Header review flags', '', *[json.dumps(s, ensure_ascii=False) for s in suspicious], '',
                f'Runtime: {elapsed:.3f}s. Shops: {shop_count}. Sources: {total_sources}. Rows: {total_rows}.', '']
    (destination / 'SUMMARY.md').write_text('\n'.join(summary), encoding='utf-8')
    (destination / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Inventory: {shop_count} shops, {total_sources} sources, {total_rows} rows; '
          f'{len(failures)} failures, {len(suspicious)} header flags; runtime {elapsed:.3f}s')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
