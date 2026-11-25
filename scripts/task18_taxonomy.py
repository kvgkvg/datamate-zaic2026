"""Refine the existing train taxonomy using archived structured measure evidence.

These are diagnostic buckets, never execution or question-text rules. Task 17's
inferred group bucket overmatches price comparisons and expiry collections; the
refinement exposes those rather than counting them as proven group gaps.
"""
from collections import Counter, defaultdict
import json
from scripts.common import ROOT
from scripts.task17_audit import stream, shape_witness, digest


def capability(row):
    evidence = row['evidence']
    if evidence.startswith('Collection measure'): return 'collection_cardinality'
    if evidence.startswith('Monotonicity'): return 'sequence_monotonicity'
    if evidence.startswith('Engine cannot verify'): return 'missing_information_verification'
    measures = row['sample_measures']
    if evidence.startswith('Count/share'):
        if set(measures) == {'qty_sold_base'} and row['answer_type'] == 'percent':
            return 'existing_price_comparison_or_plan_gap'
        if 'expiring_lots' in measures: return 'collection_cardinality'
        return 'qualifying_group_percent' if row['answer_type']=='percent' else 'qualifying_group_count'
    raise ValueError('Unknown Task 17 engine witness')


def audit():
    counts = defaultdict(Counter); assignments = []
    format_cases = {}
    for row in stream(ROOT/'docs/TASK_17_taxonomy.jsonl'):
        if row['cause']=='answer_format' and row['answer_type']=='list':
            format_cases[row['id']] = row['reference']
        if row['cause']!='engine_gap': continue
        name = capability(row)
        counts[name].update(n=1, **{row['status']:1}, **{row['confidence']:1})
        assignments.append(dict(id=row['id'],capability=name,original_evidence=row['evidence'],
                                confidence=row['confidence'],status=row['status']))
    from pipeline.common import evaluator
    score = evaluator().score_single_prediction
    contracts = Counter(); table_types = Counter(); witnesses = Counter(); witness_ids = set()
    source = ROOT/'artifacts/task17/replay/exec.jsonl'
    for sample in stream(source):
        contracts['samples'] += 1
        spec = sample.get('spec') or {}
        contracts['explicit_reductions'] += int(bool(spec.get('reduction')))
        requested = (spec.get('output') or {}).get('type','missing')
        if sample['result']['type']=='table': table_types[requested] += 1
        qid = sample['question_id']
        if qid in format_cases and shape_witness(sample['result'],format_cases[qid],score)=='table_column_to_list':
            witnesses[requested] += 1; witness_ids.add(qid)
    result = dict(total=len(assignments),capabilities=dict(sorted(counts.items())),
                  cached_contracts=dict(contracts,table_result_requested_types=dict(table_types),
                                        correct_projection_requested_types=dict(witnesses),
                                        projection_questions=len(witness_ids)),
                  taxonomy_sha256=digest(ROOT/'docs/TASK_17_taxonomy.jsonl'),
                  cached_exec_sha256=digest(source))
    from engine.repair import sample_json
    raw_source = ROOT/'artifacts/runs/train_r4x10/specs.jsonl'
    raw_counts = Counter(samples=0,unparseable=0,explicit_reductions=0)
    for sample in stream(raw_source):
        raw_counts['samples'] += 1
        try: raw = sample_json(sample)
        except (ValueError,KeyError):
            raw_counts['unparseable'] += 1; continue
        if isinstance(raw,dict) and raw.get('reduction') is not None:
            raw_counts['explicit_reductions'] += 1
    result.update(raw_cached_contracts=dict(raw_counts),raw_specs_sha256=digest(raw_source))
    out = ROOT/'artifacts/task18'; out.mkdir(parents=True,exist_ok=True)
    (out/'capabilities.json').write_text(json.dumps(result,indent=2)+'\n')
    with (out/'capabilities.jsonl').open('w') as target:
        for row in assignments: target.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2))
    return result


if __name__=='__main__': audit()
