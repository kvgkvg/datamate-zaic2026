"""Build/refresh a deduplicated exemplar bank using TRAIN answers only."""
import argparse
import json
from pathlib import Path
from scripts.common import ROOT, DATA_ROOT
from .common import read, write, train_data, evaluator


def shape(spec):
    """Keep semantic operators/dimensions while abstracting entity/date/number literals."""
    literal = {'value','values','text','date','start','end','month','year','quarter','n','lunar_year','weekday','hour','reason','k'}
    def abstract(value, key=''):
        if key in literal:
            return type(value).__name__
        if key == 'params' and isinstance(value,dict):
            structural = {'table','field','date_field','aggregation','unit'}
            return {k:abstract(v,k) if k in structural else type(v).__name__ for k,v in sorted(value.items())}
        if isinstance(value,dict): return {k:abstract(v,k) for k,v in sorted(value.items()) if v is not None}
        if isinstance(value,list): return [abstract(v,key) for v in value]
        return value
    return json.dumps(abstract(spec),sort_keys=True,ensure_ascii=False)


def bootstrap(run_dir, data_root=DATA_ROOT, out=None, refresh=False):
    run_dir = Path(run_dir)
    questions, answers = train_data(run_dir,data_root)
    score = evaluator(data_root).score_single_prediction
    specs = {r['id']:r for r in read(run_dir/'specs.jsonl')}
    summaries = {r['id']:r['summary'] for r in read(run_dir/'summaries.jsonl')}
    out = Path(out or ROOT/'artifacts/exemplars/bank.jsonl')
    bank = {}
    if not refresh:
        for row in read(out):
            if row.get('split') != 'train': raise ValueError('Existing bank contains non-train rows')
            if row['id'] not in questions: raise ValueError('Existing exemplar is not in train')
            bank[shape(row['spec'])] = row
    accepted = 0
    for row in read(run_dir/'exec.jsonl'):
        qid = row['question_id']
        if qid not in questions: raise ValueError('Execution question is not in train')
        if row.get('error') or score(row['result'],answers[qid]) != 1: continue
        spec = specs[row['id']].get('spec')
        if spec is None: continue
        q = questions[qid]
        bank.setdefault(shape(spec), dict(id=qid,split='train',question=q['question'],as_of=q['as_of_date'],
                                        capabilities=summaries[q['business_id']],spec=spec,
                                        provenance=str(run_dir.resolve())))
        accepted += 1
    write(out,[bank[k] for k in sorted(bank)])
    print(f'Correct train executions: {accepted}; distinct spec shapes: {len(bank)}; bank: {out}')
    return list(bank.values())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',required=True,type=Path)
    p.add_argument('--data-root',type=Path,default=DATA_ROOT)
    p.add_argument('--out',type=Path)
    p.add_argument('--refresh',action='store_true')
    bootstrap(**vars(p.parse_args()))


if __name__=='__main__': main()
