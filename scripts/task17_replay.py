"""Replay the explicit-comparator fix only, one train shop at a time.

Unchanged sample records are preserved exactly. Changed samples execute the archived
post-NLU spec with only the comparator replaced. Before/after execution of that
spec must reproduce the archived answer, guarding against unrelated code/canon
drift. Original run files are never written. No generation is performed.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import gc
import json
from pathlib import Path
import time
import resource

from engine import execute, Result
from engine.core import day
from engine.measures import REGISTRY
from engine.query import QuerySpec
from nlu.integration import explicit_comparison_family
from pipeline.calibrate import fit
from pipeline.common import evaluator, read, train_data, write
from pipeline.quality import measure_quality
from pipeline.run import load_shop, used_confidence
from pipeline.vote import vote, decide
from scripts.common import ROOT, DATA_ROOT
from scripts.task17_audit import digest, stream

MODEL = 'type_provenance_entity'


def corrected_spec(sample, question):
    spec = sample.get('spec')
    if not spec: return None
    family = explicit_comparison_family(question['question'], spec.get('compare_op'))
    if not family or (spec.get('compare_to') or {}).get('kind') == family: return None
    spec = deepcopy(spec)
    spec['compare_to'] = {'kind':family}
    spec['compare_period'] = None
    return QuerySpec.model_validate(spec)


def loso(records, questions, answers, score, shops):
    folds, predictions = {}, []
    for shop in shops:
        training = [r for r in records if questions[r['id']]['business_id'] != shop]
        calibration = fit(training, answers, score, MODEL)
        folds[shop] = calibration
        predictions.extend(dict(id=r['id'], business_id=shop, **decide(r, calibration))
                           for r in records if questions[r['id']]['business_id'] == shop)
    return predictions, folds


def metrics(predictions, answers, score):
    counts = Counter({1:'correct', -1:'wrong', 0:'abstain'}[score(p, answers[p['id']])] for p in predictions)
    return dict(pa=(counts['correct']-counts['wrong'])/len(predictions), n=len(predictions), **counts)


def replay(run, out, data_root=DATA_ROOT):
    started = time.monotonic()
    questions, answers = train_data(run, data_root)
    out.mkdir(parents=True, exist_ok=True)
    score = evaluator(data_root).score_single_prediction
    original_hashes = {name:digest(run/name) for name in ('exec.jsonl','pred.jsonl','specs.jsonl','pred_train_oof.jsonl','calib.json')}
    baseline_records = read(run/'pred.jsonl')
    baseline_by_id = {r['id']:r for r in baseline_records}
    baseline = read(run/'pred_train_oof.jsonl')
    shops = sorted({q['business_id'] for q in questions.values()})
    reconstructed, _ = loso(baseline_records, questions, answers, score, shops)
    if {p['id']:p for p in reconstructed} != {p['id']:p for p in baseline}:
        raise ValueError('Fixed baseline model does not reproduce archived OOF predictions')
    expected = json.loads((run/'run.json').read_text())['n']
    records, receipts = [], []
    with (out/'exec.jsonl').open('w') as target:
        for shop_id in shops:
            grouped = defaultdict(list)
            for sample in stream(run/'exec.jsonl'):
                if questions[sample['question_id']]['business_id'] == shop_id:
                    grouped[sample['question_id']].append(sample)
            changes = [(s, corrected_spec(s,questions[s['question_id']])) for ss in grouped.values() for s in ss]
            changed = {s['id']:spec for s,spec in changes if spec is not None}
            shop = None
            if changed:
                shop = load_shop(ROOT/'artifacts/canon', shop_id, ROOT/'artifacts/profiles',
                                 max(questions[k]['as_of_date'] for k in grouped))
            receipt = dict(shop=shop_id, samples=sum(map(len,grouped.values())), changed_samples=len(changed),
                           changed_questions=len({s['question_id'] for s,spec in changes if spec is not None}),
                           archived_answer_checks=0)
            for k, samples in sorted(grouped.items()):
                if len(samples) != expected or len({s['id'] for s in samples}) != expected:
                    raise ValueError('Incomplete/duplicate sample set: '+k)
                for sample in samples:
                    if sample['id'] in changed:
                        spec = changed[sample['id']]
                        shop.as_of = day(questions[k]['as_of_date'])
                        old = execute(shop, QuerySpec.model_validate(sample['spec']), calendar_path=data_root/'train/calendar.csv')
                        if old.to_dict() != sample['result']:
                            raise ValueError('Archived answer drift: '+sample['id']+' '+str(old.to_dict())+' != '+str(sample['result']))
                        receipt['archived_answer_checks'] += 1
                        answer = execute(shop,spec,calendar_path=data_root/'train/calendar.csv')
                        sample['spec'] = spec.model_dump(mode='json')
                        sample['result'] = answer.to_dict()
                        sample.pop('error', None); sample.pop('reason_code', None)
                        sample['quality'] = measure_quality(shop,spec)
                        sample['measure_kind'] = REGISTRY[spec.measure].output_kind
                        sample['profile_confidence'],sample['used_fields'] = used_confidence(shop,spec)
                        sample['repairs'] = [*sample.get('repairs',[]),'task17:explicit_comparison_family']
                        sample['repair_count'] = len(sample['repairs'])
                        if isinstance(answer,Result):
                            sample['evidence'] = answer.evidence
                            sample['entity_confidence'] = min((e['score']/100 for e in answer.evidence['entities']),default=1)
                        else:
                            sample['reason_code'] = answer.reason_code
                            sample['error'] = f'{type(answer).__name__}: {answer}'
                            sample.pop('evidence',None)
                        sample['task17'] = dict(change='explicit_comparison_family', archived_answer_verified=True)
                    target.write(json.dumps(sample,ensure_ascii=False)+'\n')
                record = dict(id=k,business_id=shop_id,**vote(samples,expected))
                if not any(s['id'] in changed for s in samples):
                    archived = baseline_by_id[k]
                    if record['candidate'] != archived['candidate'] or any(
                            record['features'].get(f) != v for f,v in archived['features'].items()):
                        raise ValueError('Unchanged-question vote drift: '+k)
                records.append(record)
            # All references to a resident shop and its rows are released here.
            del shop, grouped, changes, changed
            gc.collect()
            receipts.append(receipt)
            receipt['peak_process_rss_mib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
            if receipt['peak_process_rss_mib'] > 14*1024: raise MemoryError('14 GiB resident-memory budget exceeded')
            print(json.dumps(receipt),flush=True)
    after, folds = loso(records,questions,answers,score,shops)
    write(out/'pred.jsonl',records)
    write(out/'pred_train_oof.jsonl',after)
    calibration = fit(records,answers,score,MODEL)
    calibration.update(folds=folds,evaluation='LOSO thresholds; baseline model fixed before replay',
                       oof_pa=metrics(after,answers,score)['pa'])
    (out/'calib.json').write_text(json.dumps(calibration,indent=2)+'\n')
    result = dict(before=metrics(baseline,answers,score),after=metrics(after,answers,score), model=MODEL,
                  per_shop={},receipts=receipts, elapsed_s=time.monotonic()-started,
                  original_hashes=original_hashes,
                  originals_unchanged=all(digest(run/name)==h for name,h in original_hashes.items()))
    for shop in shops:
        before=metrics([p for p in baseline if questions[p['id']]['business_id']==shop],answers,score)
        new=metrics([p for p in after if questions[p['id']]['business_id']==shop],answers,score)
        result['per_shop'][shop] = dict(before=before,after=new,delta=new['pa']-before['pa'])
    (out/'replay.json').write_text(json.dumps(result,indent=2)+'\n')
    if not result['originals_unchanged']: raise ValueError('Original artifacts changed')
    print(json.dumps({k:result[k] for k in ('before','after','elapsed_s')},indent=2))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,default=ROOT/'artifacts/runs/train_r4x10')
    parser.add_argument('--out',type=Path,default=ROOT/'artifacts/task17/replay')
    args=parser.parse_args()
    replay(args.run,args.out)


if __name__=='__main__': main()
