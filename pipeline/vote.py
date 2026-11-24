"""Execution-equivalent voting across any number of named generation sources."""
from collections import Counter
from .common import evaluator

_SCORER = None


def equivalent(left, right):
    global _SCORER
    if _SCORER is None: _SCORER = evaluator().score_single_prediction
    return _SCORER(left, right) == 1


def vote(samples, expected=None):
    expected = max(expected or len(samples), len(samples), 1)
    clusters = []
    for original in samples:
        row = dict(original)
        answer = row['result']
        if answer['type'] == 'unanswerable' and answer.get('reason_code') not in ('period_outside_data','info_not_recorded'):
            continue
        if row.get('error') or answer['type'] == 'abstain': continue
        for cluster in clusters:
            if equivalent(answer, cluster[0]['result']):
                cluster.append(row); break
        else: clusters.append([row])
    clusters.sort(key=lambda c:-len(c))
    winner = clusters[0] if clusters else []
    tied = len(clusters)>1 and len(clusters[0]) == len(clusters[1])
    features = dict(derived_dependency=any(s.get('evidence',{}).get('derived_dependency',False) for s in winner), vote_share=len(winner)/expected, distinct_answers=len(clusters),
                    executor_errors=sum(bool(s.get('error')) for s in samples),
                    repair_count=sum(s.get('repair_count',0) for s in winner),
                    spec_validity=sum(bool(s.get('spec_valid')) for s in samples)/expected,
                    capability_failed=all(s.get('capability_failed',False) for s in winner) if winner else False,
                    llm_unanswerable=any(s.get('llm_unanswerable',s.get('measure_kind') == 'unanswerable') for s in winner),
                    missing_samples=max(0,expected-len(samples)), tied=tied,
                    sources=dict(Counter(s.get('source','unknown') for s in samples)),
                    measure_kind=Counter(s.get('measure_kind','unknown') for s in winner).most_common(1)[0][0] if winner else 'unknown',
                    entity_confidence=min((s.get('entity_confidence',1) for s in winner),default=0),
                    profile_confidence=min((s.get('profile_confidence',0.5) for s in winner),default=0))
    for name in ('qty_base_missing_ratio', 'goods_qty_base_missing_ratio', 'parse_failure_ratio', 'warning_count'):
        features[name] = max((s.get('quality',{}).get(name,0) for s in samples),default=0)
    features['dependency_quality_failed'] = any(s.get('quality',{}).get('dependency_quality_failed',False) for s in winner)
    features['convention_dependency'] = any(s.get('quality',{}).get('convention_dependency',False) for s in winner)
    candidate = winner[0]['result'] if winner and not tied else {'type':'abstain'}
    return dict(candidate=candidate, features=features)


def decide(record, calibration=None):
    calibration = calibration or {}
    candidate, features = record['candidate'], record['features']
    if candidate['type'] == 'unanswerable' and candidate.get('reason_code') not in ('period_outside_data','info_not_recorded'):
        return {'type':'abstain'}
    from .calibrate import threshold_key
    key = threshold_key(record, calibration.get('model', 'type'))
    threshold = calibration.get('thresholds',{}).get(key,calibration.get('default_threshold',2/3))
    if features['tied'] or candidate['type']=='abstain' or features['vote_share'] < threshold:
        return {'type':'abstain'}
    if (candidate['type'] == 'unanswerable' and features.get('llm_unanswerable')
            and not calibration.get('allow_llm_unanswerable', False)):
        # Missing-capability results are independently verified by the engine.
        if not features.get('capability_failed'): return {'type':'abstain'}
    return candidate
