"""Replay cached post-NLU train plans sequentially; never infer new operations.

Task 17 execution records supply the baseline, including its comparator fix.
Every executable cached plan is checked on current canon, one shop at a time;
identical plans within one question share a deterministic engine execution. Failed
parse records have no executable plan and are preserved. Successful unchanged
answers retain archived voting features. Only the requested-list table adapter
can change an old answer; unrelated drift fails the replay.
"""
import argparse
from collections import defaultdict
import gc
import fcntl
import json
from pathlib import Path
import resource
import time

from engine import execute, Result
from engine.core import day
from engine.errors import Unanswerable
from engine.query import QuerySpec, entity_score, entity_tokens
from pipeline.common import read, write, evaluator, train_data, _jsonable
from pipeline.run import load_shop
from pipeline.vote import vote
from scripts.common import ROOT, DATA_ROOT
from scripts.task17_audit import stream, digest
from scripts.task17_replay import loso, metrics, MODEL


def serialized_result(answer):
    """Use the pipeline writer's wire representation before archive comparison."""
    return json.loads(json.dumps(answer.to_dict(),default=_jsonable,allow_nan=False))


def execute_cached(shop, spec, sample, calendar_path=None):
    try:
        answer = execute(shop,spec,calendar_path=calendar_path)
    except Unanswerable as exc:
        answer = exc
    except Exception as exc:
        # Failed engine samples remain votes too. Reproduce the archived
        # exception exactly; never suppress a newly introduced failure.
        if (sample['result'] == {'type':'abstain','reason_code':'engine_exception'}
                and sample.get('error') == f'{type(exc).__name__}: {exc}'):
            return None, sample['result']
        raise
    return answer, serialized_result(answer)


def replay_sample(shop, spec, sample, calendar_path, memo):
    """Identical validated plans at the same question/as_of share execution."""
    key = spec.model_dump_json()
    fresh = key not in memo
    if fresh:
        answer, result = execute_cached(shop,spec,sample,calendar_path)
        memo[key] = answer,result,sample.get('error') if answer is None else None
    answer,result,error = memo[key]
    if answer is None and (sample.get('error') != error or sample['result'] != result):
        raise ValueError('Archived exception drift for an identical plan')
    return answer,result,fresh


def replay(source, out, data_root=DATA_ROOT):
    lock_path = ROOT/'artifacts/task18/local_replay.lock'
    lock_path.parent.mkdir(parents=True,exist_ok=True)
    with lock_path.open('a') as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: raise RuntimeError('Another Task 18 replay is active')
        return _replay(source,out,data_root)


def _replay(source, out, data_root):
    started = time.monotonic()
    questions, answers = train_data(ROOT/'artifacts/runs/train_r4x10', data_root)
    score = evaluator(data_root).score_single_prediction
    hashes = {str(p):digest(p) for p in sorted(source.glob('*')) if p.is_file()}
    baseline = read(source/'pred_train_oof.jsonl')
    baseline_records = read(source/'pred.jsonl')
    shops = sorted({q['business_id'] for q in questions.values()})
    reconstructed, _ = loso(baseline_records,questions,answers,score,shops)
    if {p['id']:p for p in reconstructed} != {p['id']:p for p in baseline}:
        raise ValueError('Task 17 baseline LOSO reconstruction failed')
    archived_records = {r['id']:r for r in baseline_records}
    out.mkdir(parents=True,exist_ok=True)
    records, receipts = [], []
    with (out/'exec.jsonl').open('w') as target:
        for shop_id in shops:
            grouped = defaultdict(list)
            for row in stream(source/'exec.jsonl'):
                if questions[row['question_id']]['business_id'] == shop_id:
                    grouped[row['question_id']].append(row)
            shop = load_shop(ROOT/'artifacts/canon',shop_id,ROOT/'artifacts/profiles',
                             max(questions[k]['as_of_date'] for k in grouped))
            receipt = dict(shop=shop_id, samples=0, executed=0, preserved_parse_failures=0,
                           changed_samples=0, changed_questions=0, reproduced_engine_exceptions=0,
                           engine_invocations=0)
            answer = result = spec = None
            memo = {}
            for qid,samples in sorted(grouped.items()):
                if len(samples)!=10 or len({s['id'] for s in samples})!=10:
                    raise ValueError('Incomplete sample set: '+qid)
                changed = False
                memo = {}
                shop.as_of = day(questions[qid]['as_of_date'])
                for sample in samples:
                    receipt['samples'] += 1
                    if not sample.get('spec') or not sample.get('spec_valid'):
                        receipt['preserved_parse_failures'] += 1
                    else:
                        spec = QuerySpec.model_validate(sample['spec'])
                        answer, result, fresh = replay_sample(shop,spec,sample,data_root/'train/calendar.csv',memo)
                        receipt['executed'] += 1
                        receipt['engine_invocations'] += int(fresh)
                        receipt['reproduced_engine_exceptions'] += int(answer is None)
                        if result != sample['result']:
                            # Abstention reason wording does not change any vote or feature.
                            if result['type'] == sample['result']['type'] == 'abstain':
                                pass
                            elif (spec.output.type == 'list' and sample['result']['type'] == 'table'
                                  and isinstance(answer,Result)):
                                sample['result'] = result
                                sample['evidence'] = answer.evidence
                                sample.pop('error',None); sample.pop('reason_code',None)
                                receipt['changed_samples'] += 1; changed = True
                            else:
                                raise ValueError(f'Unrelated execution drift: {sample["id"]}: {result} != {sample["result"]}')
                    target.write(json.dumps(sample,ensure_ascii=False)+'\n')
                record = dict(id=qid,business_id=shop_id,**vote(samples,10))
                if not changed:
                    archived = archived_records[qid]
                    if record['candidate']!=archived['candidate'] or any(record['features'].get(k)!=v for k,v in archived['features'].items()):
                        raise ValueError('Archived feature drift: '+qid)
                receipt['changed_questions'] += int(changed)
                records.append(record)
                # Keep query-specific vector windows bounded, retaining base frames.
                shop.__dict__.pop('_vector_windows',None)
                shop.__dict__.pop('_vector_results',None)
            # Error tracebacks can retain executor frames and the shop. Drop
            # all cached answers before collecting, then load the next shop.
            del shop, grouped, memo, answer, result, spec
            entity_score.cache_clear(); entity_tokens.cache_clear(); gc.collect()
            receipt['peak_process_rss_mib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
            if receipt['peak_process_rss_mib'] > 14*1024: raise MemoryError('14 GiB budget exceeded')
            receipts.append(receipt)
            print(json.dumps(receipt),flush=True)
    after, folds = loso(records,questions,answers,score,shops)
    write(out/'pred.jsonl',records); write(out/'pred_train_oof.jsonl',after)
    (out/'folds.json').write_text(json.dumps(folds,indent=2)+'\n')
    summary = dict(before=metrics(baseline,answers,score),after=metrics(after,answers,score),
                   model=MODEL,receipts=receipts,elapsed_s=time.monotonic()-started,per_shop={},
                   original_hashes=hashes,originals_unchanged=all(digest(Path(p))==h for p,h in hashes.items()))
    for shop_id in shops:
        old = metrics([p for p in baseline if questions[p['id']]['business_id']==shop_id],answers,score)
        new = metrics([p for p in after if questions[p['id']]['business_id']==shop_id],answers,score)
        summary['per_shop'][shop_id] = dict(before=old,after=new,delta=new['pa']-old['pa'])
    (out/'replay.json').write_text(json.dumps(summary,indent=2)+'\n')
    if not summary['originals_unchanged']: raise ValueError('Source artifacts changed')
    print(json.dumps({k:summary[k] for k in ('before','after','elapsed_s')},indent=2))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'artifacts/task17/replay')
    parser.add_argument('--out',type=Path,default=ROOT/'artifacts/task18/replay')
    args = parser.parse_args()
    replay(args.source,args.out)


if __name__ == '__main__': main()
