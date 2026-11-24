"""Read only Stage F responses; no labels, inference or profile writes.

Run before archiving responses, or pass --responses .../responses_v1.jsonl.
Baseline reference validation is loaded from the requested TASK 16 base commit.
"""
import argparse
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import re
import subprocess

from canon.profile import Conventions
from canon.profiler import _json, collect_stage, load_profile
from canon.convention_io import collect_sample

BASE = '6bc1c73fb7727feaa54ab7af8e06e77bb3fc10ab'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--responses', type=Path, default=Path('artifacts/profiler/F/responses.jsonl'))
    parser.add_argument('--requests', type=Path, default=Path('artifacts/profiler/F/requests.jsonl'))
    parser.add_argument('--out', type=Path, default=Path('artifacts/task16b/response_analysis.json'))
    args = parser.parse_args()
    # Preserve the exact pre-fix validator, including its permissive vocabulary.
    baseline = {'__name__': 'task16_baseline_conventions'}
    source = subprocess.run(['git', 'show', BASE + ':canon/conventions.py'], check=True, text=True, capture_output=True).stdout
    exec(compile(source, 'task16_baseline_conventions.py', 'exec'), baseline)
    records = [json.loads(line) for line in args.responses.read_text().splitlines() if line.strip()]
    requests = {r['id']: r for r in map(json.loads, args.requests.read_text().splitlines())}
    profiles = {json.loads(rid)[0]: load_profile(Path('artifacts/profiles')/(json.loads(rid)[0]+'.json')) for rid in requests}
    sections = {s: Counter() for s in Conventions.model_fields}
    section_records = {s: {k: set() for k in ('shape', 'reference', 'nonempty_reference')} for s in sections}
    totals, kinds, usage = Counter(), Counter(), Counter()
    details = []
    valid_records = set()
    json_records = set()
    for record in records:
        shop = json.loads(record['id'])[0]
        profile = profiles[shop]
        for key, value in record.get('usage', {}).items():
            if isinstance(value, (int, float)): usage[key] += value
        for i, text in enumerate(record['choices']):
            totals['choices'] += 1
            item = dict(id=record['id'], choice=i, sections={})
            try:
                data = _json(text)
                if not isinstance(data, dict): raise ValueError('not an object')
                totals['json_objects'] += 1
                json_records.add(record['id'])
            except ValueError:
                totals['json_failures'] += 1
                item['json'] = 'invalid/truncated'
                details.append(item)
                continue
            for section, counter in sections.items():
                value = data.get(section)
                counter['explicit_nonnull'] += int(value is not None)
                counter['nonempty'] += bool(value)
                try:
                    candidate = Conventions.model_validate({section: value})
                    counter['shape_valid'] += 1
                    section_records[section]['shape'].add(record['id'])
                    counter['nonempty_shape_valid'] += bool(value)
                    baseline['validate_references'](profile, candidate)
                    counter['reference_valid'] += 1
                    section_records[section]['reference'].add(record['id'])
                    if value: section_records[section]['nonempty_reference'].add(record['id'])
                    counter['nonempty_reference_valid'] += bool(value)
                    item['sections'][section] = 'valid' if value else 'empty/absent'
                except (ValueError, re.error) as exc:
                    message = str(exc)
                    category = ('unknown_reference' if 'Unknown convention reference' in message else
                                'key_arity' if 'equal arity' in message else
                                'capture_count' if 'capture count' in message else 'shape_or_required_key')
                    counter[category] += 1
                    item['sections'][section] = category
            try:
                baseline['validate_references'](profile, Conventions.model_validate(data))
                totals['whole_baseline_valid'] += 1
                valid_records.add(record['id'])
            except (ValueError, re.error): pass
            # Structural observations count choices, not individual errors; overlap allowed.
            grain = data.get('grain') or {}
            if isinstance(grain, dict) and any(isinstance(v, dict) and isinstance(v.get('grain'), dict) for v in grain.values()):
                kinds['grain_nested_under_grain'] += 1
            composite = data.get('composite_columns') or {}
            if isinstance(composite, dict) and any(isinstance(v, dict) and isinstance(v.get('pattern'), dict) for v in composite.values()):
                kinds['composite_nested_under_pattern'] += 1
            rules = data.get('row_kinds') or {}
            patterns = [r.get('patterns', {}) for rs in rules.values() if isinstance(rs, list)
                        for r in rs if isinstance(r, dict)] if isinstance(rules, dict) else []
            if any(isinstance(p, dict) and any(k in ('^$', '.*', '^.*$', '^\\d+$') for k in p) for p in patterns):
                kinds['regex_used_as_column_name'] += 1
            if any(isinstance(p, dict) and any(v in ('', '.*', '^.*$', '.+', '^.+$', '^') for v in p.values()) for p in patterns):
                kinds['empty_or_universal_row_pattern'] += 1
            raw = {c for m in profile.mappings.values() for cols in m.columns.values() for c in cols}
            canonical = {h.field for m in profile.mappings.values() for cols in m.columns.values() for h in cols.values()}
            keys = [k for columns in grain.values() if isinstance(columns, dict)
                    for rule in columns.values() if isinstance(rule, dict) for k in rule.get('key', [])] if isinstance(grain, dict) else []
            if any(k in raw - canonical for k in keys): kinds['raw_header_in_grain_key'] += 1
            if any(k in raw - canonical for k in keys) and any(k in canonical for k in keys):
                kinds['mixed_raw_and_canonical_grain_keys'] += 1
            try:
                salvaged, rejected = collect_sample(data, profile)
                totals['new_usable_choices'] += 1
                totals['new_nonempty_choices'] += any(salvaged.values())
                for s, v in salvaged.items():
                    sections[s]['new_nonempty_salvaged'] += bool(v)
                item['new_rejected_entries'] = len(rejected)
            except ValueError:
                totals['new_unusable_choices'] += 1
            details.append(item)
    # Exercise real all-shop collection without saving any returned profile.
    with contextlib.redirect_stdout(io.StringIO()) as log:
        updated = collect_stage(args.requests, args.responses, profiles, {})
    totals['new_shops_nonempty'] = sum(any(p.conventions.model_dump().values()) for p in updated.values())
    totals['new_shops_empty'] = len(updated) - totals['new_shops_nonempty']
    totals['whole_baseline_valid'] += 0
    totals['records_with_json_object'] = len(json_records)
    for section, sets in section_records.items():
        sections[section].update({f'records_{key}_valid':len(ids) for key,ids in sets.items()})
    output = dict(base=BASE, records=len(records), requests=len(requests), expected_choices=sum(r['n'] for r in requests.values()),
                  missing_requests=sorted(set(requests)-{r['id'] for r in records}), totals=totals,
                  records_with_whole_valid_choice=len(valid_records), sections=sections, observations=kinds,
                  usage=usage, choices=details)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
    args.out.with_suffix('.collect.log').write_text(log.getvalue())
    print(json.dumps({k:v for k,v in output.items() if k != 'choices'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
