"""Train-only, sequential cached-execution taxonomy for TASK 17.

Assignments are diagnostic hypotheses unless marked mechanical. No label or
shop-specific exceptions enter the rules. PA opportunity is an oracle ceiling,
not a prediction that one repair will recover every question in a category.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

from nlu.normalize import fold, normalize
from nlu.temporal import tag
from engine.period import resolve
from engine.core import day
from pipeline.common import evaluator, read, train_data, write
from scripts.common import ROOT, DATA_ROOT

CAUSES = ('spec_wrong', 'engine_gap', 'entity_resolution', 'answer_format',
          'canon_data', 'calibration_abstain', 'vote_split')


def stream(path):
    with Path(path).open(encoding='utf-8') as source:
        for line in source:
            if line.strip(): yield json.loads(line)


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''): h.update(block)
    return h.hexdigest()


def shape_witness(answer, reference, score):
    """Require official equivalence after a value-preserving projection."""
    value = answer.get('answer')
    proposals = []
    if answer['type'] == 'table' and isinstance(value, dict):
        rows = value.get('rows', [])
        if rows and all(isinstance(r, list) for r in rows):
            for i in range(min(map(len, rows))):
                proposals.append(('table_column_to_list', dict(type='list', answer=[r[i] for r in rows])))
    if answer['type'] == 'list' and isinstance(value, list) and len(value) == 1:
        proposals.append(('singleton_to_scalar', dict(type=reference['type'], answer=value[0])))
    if answer['type'] in ('number', 'percent') and reference['type'] in ('number', 'percent'):
        proposals.append(('numeric_type_only', dict(type=reference['type'], answer=value)))
    for reason, proposal in proposals:
        if score(proposal, reference) == 1: return reason
    return None


def classify(question, reference, prediction, record, samples, score):
    candidate = record['candidate']
    if prediction['type'] == 'abstain' and score(candidate, reference) == 1:
        return 'calibration_abstain', 'mechanical', 'Officially correct candidate withheld; share=' + str(record['features']['vote_share'])
    if any(score(s['result'], reference) == 1 for s in samples):
        return 'vote_split', 'mechanical', 'Officially correct cached sample exists, but candidate is not correct (including tied votes).'
    for answer in [candidate, *(s['result'] for s in samples)]:
        witness = shape_witness(answer, reference, score)
        if witness:
            return 'answer_format', 'mechanical', witness + ': value projection passes official scorer.'
    text = fold(normalize(question['question']))
    errors = Counter(s.get('error') for s in samples if s.get('error'))
    specs = [s['spec'] for s in samples if s.get('spec')]
    measures = Counter(s['measure'] for s in specs)
    primary = measures.most_common(1)[0][0] if measures else None
    if re.search(r'\bcung ky thang truoc\b', text) and sum(
            (s.get('compare_to') or {}).get('kind') == 'same_period_last_year' for s in specs) > len(samples) / 2:
        return 'spec_wrong', 'mechanical', 'Question explicitly names same period last month; majority specs instead name same period last year.'
    if any(s.get('spec', {}).get('measure') == 'unsold_items'
           and s['spec'].get('output', {}).get('type') == 'number'
           and 'Kết quả không phải một số' in s.get('error', '') for s in samples):
        return 'engine_gap', 'mechanical', 'Collection measure with numeric output has no cardinality reduction.'
    # These need a reduction over groups, absent from the current QuerySpec:
    # threshold is applied to each group but output number cannot count groups;
    # share_of_total computes a measure share, not the share of qualifying groups.
    group_count = (re.search(r'(?:so|may|nhieu|tong cong).*?(?:ngay|khach|mat hang|san pham)', text)
                   and re.search(r'(?:tu|it nhat|tren|>=|≥).*?\d|\d.*?(?:tro len|don khac nhau)', text))
    if group_count and reference['type'] in ('number', 'percent'):
        return 'engine_gap', 'inferred', 'Count/share of groups satisfying an aggregate predicate; QuerySpec lacks an outer group reduction. '
    if reference['type'] == 'boolean' and re.search(r'tang lien tuc|thang sau co luon cao hon|co phai.*cao hon.*cao hon', text):
        return 'engine_gap', 'inferred', 'Monotonicity across a sequence needs an all-adjacent-pairs reduction, absent from QuerySpec.'
    # Missing capabilities are only evidence of a canonical defect when the
    # required concept is actually answerable in train. Wrong measures are
    # screened first; absence alone never proves the raw source is missing.
    purchase_intent = bool(re.search(r'nhap|nha cung cap', text))
    wrong_purchase = purchase_intent and primary and not primary.startswith(('purchase', 'avg_purchase', 'supplier'))
    if wrong_purchase:
        return 'spec_wrong', 'inferred', f'Purchase question planned as {primary}; sales/stock operation does not express requested purchase measure.'
    if re.search(r'\bsize\s+\w+\b', text) and any(
            re.search(r'\bsize\b', fold(str(e.get('text',e.get('value','')))))
            for spec in specs for e in [*spec.get('entities',[]),*spec.get('filters',[])]
            if e.get('dim') in ('product','product_name','product_id')):
        return 'spec_wrong', 'inferred', 'Requested size predicate was generated as a product entity instead of a size filter.'
    missing = [e for e in errors if e.startswith('Unanswerable: Thiếu')]
    if missing and all('Thiếu chiều' in e for e in missing) and primary and primary.startswith('stock'):
        return 'spec_wrong', 'inferred', 'Stock view has canonical base-unit fields; generated filter/group instead requests an unavailable dimension: ' + '; '.join(missing)
    if missing and reference['type'] != 'unanswerable' and sum(errors[e] for e in missing) > len(samples) / 2:
        operation_matches = (not re.search(r'het han|han dung',text) or primary and primary.startswith(('nearest_expiry','expiring')))
        operation_matches &= not bool(re.search(r'chenh lech.*nhap.*ban',text))
        if operation_matches and primary and primary.startswith(('stock', 'nearest_expiry', 'expiring', 'purchase', 'avg_purchase')):
            return 'canon_data', 'inferred', 'Answerable train concept, but required canonical table/field is missing: ' + '; '.join(missing)
    if errors and sum(n for e, n in errors.items() if e.startswith('Ambiguous:')) > len(samples) / 2:
        return 'entity_resolution', 'inferred', 'Entity resolution is the dominant failed boundary: ' + '; '.join(e for e in errors if e.startswith('Ambiguous:'))
    if reference['type'] == 'unanswerable' and errors and all(s['result']['type'] == 'abstain' for s in samples):
        return 'engine_gap', 'inferred', 'Engine cannot verify absent information from cached capabilities: ' + '; '.join(errors)
    # Simple unfiltered, non-comparative, unanimous scalar totals are useful
    # canonical-data hypotheses. More complex computations remain plan hypotheses.
    simple = [s for s in specs if s['measure'] in ('revenue', 'avg_order_value')
              and not any(s.get(k) for k in ('filters', 'entities', 'group_by', 'compare_op', 'outputs', 'series'))]
    if (reference['type'] == candidate['type'] == 'number'
            and record['features']['vote_share'] == 1 and len(simple) == len(samples)
            and not re.search(r'\bca\b|\bgio\b',text)
            and re.search(r'doanh thu|trung binh.*don|gia tri.*don', text)):
        matches = [m for m in tag(question['question'],question['as_of_date']) if m.role=='main' and m.confidence>=.9]
        if len(matches)==1:
            bounds = samples[0].get('data_range',{})
            def window(period):
                p = resolve(period,question['as_of_date'],day(bounds.get('start')),day(bounds.get('end')),DATA_ROOT/'train/calendar.csv')
                return p.start,p.end,p.hours,p.weekday
            try:
                expected = window(matches[0].period)
                if any(window(s['period']) != expected for s in simple):
                    return 'spec_wrong', 'mechanical', 'Scalar total uses a different main window from the unique high-confidence question date tag.'
                return 'canon_data', 'inferred', 'Unanimous unfiltered scalar, with independently matching question period, disagrees with train; canonical amounts/grain suspected (no raw-source proof).'
            except (ValueError,TypeError): pass
    return 'spec_wrong', 'inferred', 'Remaining plan-semantic hypothesis (measure/filter/window/group/output); no equivalent cached value. Measures=' + str(dict(measures)) + '; errors=' + str(dict(errors))


def aggregate(rows, total):
    counts = Counter(r['status'] for r in rows)
    opportunity = sum(r['oracle_reward_gain'] for r in rows)
    return dict(n=len(rows), wrong=counts['wrong'], abstain=counts['abstain'],
                oracle_reward_gain=opportunity, oracle_pa_gain=opportunity / total,
                mechanical=sum(r['confidence'] == 'mechanical' for r in rows))


def audit(run, out, data_root=DATA_ROOT):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    questions, answers = train_data(run, data_root)
    score = evaluator(data_root).score_single_prediction
    records = {r['id']: r for r in read(run / 'pred.jsonl')}
    predictions = {r['id']: r for r in read(run / 'pred_train_oof.jsonl')}
    if not set(questions) == set(records) == set(predictions): raise ValueError('Incomplete train run')
    failures = {k for k, p in predictions.items() if score(p, answers[k]) != 1}
    rows = []
    for shop in sorted({q['business_id'] for q in questions.values()}):
        # Scan the compact cache, retaining execution records for one shop only.
        grouped = defaultdict(list)
        for sample in stream(run / 'exec.jsonl'):
            k = sample['question_id']
            if k in failures and questions[k]['business_id'] == shop: grouped[k].append(sample)
        for k in sorted(failures):
            if questions[k]['business_id'] != shop: continue
            if len(grouped[k]) != json.loads((run / 'run.json').read_text())['n']:
                raise ValueError('Incomplete cached question: ' + k)
            cause, confidence, evidence = classify(questions[k], answers[k], predictions[k], records[k], grouped[k], score)
            reward = score(predictions[k], answers[k])
            rows.append(dict(id=k, shop=shop, answer_type=answers[k]['type'],
                             question=questions[k]['question'], reference=answers[k], prediction=predictions[k],
                             candidate=records[k]['candidate'], cause=cause, confidence=confidence,
                             evidence=evidence, status='wrong' if reward == -1 else 'abstain',
                             oracle_reward_gain=1-reward,
                             sample_measures=dict(Counter(s.get('spec', {}).get('measure', 'invalid') for s in grouped[k])),
                             sample_errors=dict(Counter(s.get('error') for s in grouped[k] if s.get('error')))))
        del grouped
    if len(rows) != len(failures): raise ValueError('Taxonomy is incomplete')
    write(out / 'taxonomy.jsonl', rows)
    summary = dict(questions=len(questions), failures=len(rows),
                   baseline_counts=dict(Counter({1:'correct', -1:'wrong', 0:'abstain'}[score(p, answers[k])] for k,p in predictions.items())),
                   baseline_pa=sum(score(p, answers[k]) for k,p in predictions.items()) / len(questions),
                   by_cause={c: aggregate([r for r in rows if r['cause']==c], len(questions)) for c in CAUSES},
                   by_type={}, by_shop={},
                   inputs={name:digest(run/name) for name in ('exec.jsonl','pred.jsonl','pred_train_oof.jsonl','specs.jsonl','calib.json')})
    for field, destination in [('answer_type','by_type'), ('shop','by_shop')]:
        for value in sorted({r[field] for r in rows}):
            summary[destination][value] = {c:aggregate([r for r in rows if r[field]==value and r['cause']==c], len(questions)) for c in CAUSES}
    (out / 'taxonomy_summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(summary['by_cause'], indent=2))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, default=ROOT/'artifacts/runs/train_r4x10')
    parser.add_argument('--out', type=Path, default=ROOT/'artifacts/task17')
    args = parser.parse_args()
    audit(args.run, args.out)


if __name__ == '__main__': main()
