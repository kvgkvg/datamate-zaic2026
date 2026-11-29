"""Cloud pipeline: python -m pipeline.run --split train --stage all --n 6."""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import time
from collections import defaultdict

from engine import Shop, QuerySpec, execute, Result
from engine.core import day
from engine.measures import REGISTRY
from engine.repair import parse_sample
from llm.remote_runner import run_batch
from scripts.common import ROOT, DATA_ROOT, SPLITS, split_folder
from .common import read, write, append, repair
from .prompt import Retriever, summarize, build_messages, request_schema
from .vote import vote, decide
from nlu.integration import parse_question_sample, entity_overrides
from engine.errors import Ambiguous


def progress(folder, stage, completed, total, started):
    elapsed = time.monotonic()-started
    row = dict(stage=stage, completed=completed, total=total, elapsed_s=round(elapsed,2),
               eta_s=round(elapsed*(total-completed)/completed,2) if completed else None)
    append(Path(folder)/'progress.log',row)
    print(json.dumps(row),flush=True)


def load_shop(canon_dir, shop_id, profile_dir=None, as_of=None):
    if Path(shop_id).name != shop_id: raise ValueError('Invalid shop ID')
    shop = Shop.load(Path(canon_dir)/shop_id,as_of=as_of)
    path = Path(profile_dir)/f'{shop_id}.json' if profile_dir else None
    if path and path.exists():
        profile = json.loads(path.read_text())
        shop.metadata['profile'] = profile
        shop.metadata['confidence'] = profile.get('confidence',{})
        dates = profile.get('date_range',{})
        shop.data_start = day(dates.get('first')) or shop.data_start
        shop.data_end = day(dates.get('last')) or shop.data_end
        inventory = Path(profile_dir).parent/'inventory'/f'{shop_id}.json'
        if inventory.is_file():
            from scripts.inventory import load_inventory
            from canon.headers import restore_stock_dates
            count = restore_stock_dates(shop.tables, load_inventory(inventory).get('readme',''), shop.data_end)
            if count: shop.metadata['derivations']['stock.as_of=documented_last_data_day'] = count
    # TASK 03 retains colon in logical other-table names; expose engine's other_* names too.
    for role in list(shop.tables):
        if role.startswith('other:'): shop.tables.setdefault('other_'+role[6:],shop.tables[role])
    return shop


def used_confidence(shop, spec):
    caps = list(REGISTRY[spec.measure].required_capabilities) if spec.measure in REGISTRY else []
    fields = [f.dim for f in spec.filters]+spec.group_by+[e.dim for e in spec.entities]
    if spec.params.get('field'): fields.append(spec.params['field'])
    used = sorted(set(caps+fields))
    confidence = shop.metadata.get('confidence',{})
    values = []
    for key in used:
        matches = [v for k,v in confidence.items() if k==key or k.endswith('.'+key) or key.startswith(k+'.')]
        values.append(min(matches) if matches else 0.5)
    return min(values, default=0.5), used


def execute_shop(task, *, shop=None):
    shop_id, samples, questions, canon_dir, profile_dir, calendar = task
    try:
        if shop is None:
            shop = load_shop(canon_dir,shop_id,profile_dir,max(q['as_of_date'] for q in questions.values()))
        load_error = None
    except Exception as exc:
        shop = None; load_error = f'{type(exc).__name__}: {exc}'
    output = []
    for row in samples:
        result = dict(id=row['id'], question_id=row['question_id'], source=row['source'],
                      spec_valid=False, entity_confidence=0, profile_confidence=0.5, measure_kind='unknown')
        try:
            if load_error: raise RuntimeError(load_error)
            result['data_range'] = dict(start=str(shop.data_start),end=str(shop.data_end))
            question = questions[row['question_id']]
            spec, repairs, result['nlu_changes'] = parse_question_sample(row, question)
            from nlu.entities import screen_entities
            result['entity_mentions_dropped'] = screen_entities(spec, question['as_of_date'])
            try:
                result['entity_filter_additions'] = entity_overrides(spec, question['question'], shop)
            except Ambiguous:
                result['entity_filter_ambiguity'] = True
                raise
            result['repairs'] = repairs
            result['repair_count'] = len(repairs)
            result['spec'] = spec.model_dump(mode='json')
            if spec.measure != 'unanswerable' and spec.measure not in REGISTRY: raise ValueError('Unknown measure')
            from .quality import measure_quality
            result['quality'] = measure_quality(shop, spec)
            result['spec_valid'] = True
            result['llm_unanswerable'] = spec.measure == 'unanswerable'
            shop.as_of = day(questions[row['question_id']]['as_of_date'])
            answer = execute(shop,spec,calendar_path=calendar)
            result['result'] = answer.to_dict()
            if not isinstance(answer, Result): result['reason_code'] = answer.reason_code
            result['capability_failed'] = (spec.measure == 'unanswerable' and answer.type == 'unanswerable') if not isinstance(answer, Result) else False
            result['measure_kind'] = REGISTRY[spec.measure].output_kind if spec.measure in REGISTRY else 'unanswerable'
            result['profile_confidence'],result['used_fields'] = used_confidence(shop,spec)
            if isinstance(answer, Result):
                result['evidence'] = answer.evidence
                result['entity_confidence'] = min((e['score']/100 for e in answer.evidence['entities']), default=1)
            elif answer.type == 'abstain':
                if spec.measure == 'unanswerable':
                    result['error'] = f'{type(answer).__name__}: {answer}'
                else: result['error'] = f'{type(answer).__name__}: {answer}'
        except Exception as exc:
            code = ('ambiguous_entity' if isinstance(exc,Ambiguous) else
                    'shop_load_error' if load_error else
                    'invalid_spec' if not result['spec_valid'] else 'engine_exception')
            result.update(result={'type':'abstain','reason_code':code},reason_code=code,
                          error=f'{type(exc).__name__}: {exc}')
        output.append(result)
    return output


def execution_stage(folder, questions, canon_dir, profile_dir, calendar, workers=4):
    # Keep the workers argument for CLI compatibility; the 14 GB budget permits
    # one resident shop. Each question still runs in a killable child process.
    specs = read(Path(folder)/'specs.jsonl')
    existing = repair(Path(folder)/'exec.jsonl')
    seen = {r['id'] for r in existing}
    grouped = defaultdict(list)
    for row in specs:
        if row['id'] not in seen: grouped[questions[row['question_id']]['business_id']].append(row)
    tasks = [(shop, rows, {r['question_id']:questions[r['question_id']] for r in rows},
              str(canon_dir),str(profile_dir),str(calendar)) for shop,rows in sorted(grouped.items())]
    started = time.monotonic(); completed = 0
    progress(folder,'exec',0,len(tasks),started)
    from .execution import isolated_shop
    for task in tasks:
        for row in isolated_shop(task): append(Path(folder)/'exec.jsonl',row)
        completed += 1; progress(folder,'exec',completed,len(tasks),started)
    if not (Path(folder)/'exec.jsonl').exists(): write(Path(folder)/'exec.jsonl',[])


def vote_stage(folder, questions, split, n, calibration=None):
    grouped = defaultdict(list)
    for row in read(Path(folder)/'exec.jsonl'): grouped[row['question_id']].append(row)
    records, predictions = [], []
    started = time.monotonic()
    for qid,q in questions.items():
        record = dict(id=qid,business_id=q['business_id'],**vote(grouped[qid],n))
        record['prediction'] = dict(id=qid,**decide(record,calibration))
        records.append(record); predictions.append(record['prediction'])
    write(Path(folder)/'pred.jsonl',records)
    write(Path(folder)/f'pred_{split}.jsonl',predictions)
    progress(folder,'vote',len(records),len(records),started)
    return records


async def generate(folder, questions, rulebook, canon_dir, profile_dir, bank, n, model,
                   concurrency=32, max_tokens=2048, base_url='http://localhost:8000/v1', complete=None):
    requests = []
    summaries = []
    bank_rows = read(bank)
    train_q = Path(DATA_ROOT)/'train'/'questions.jsonl'
    if train_q.exists():
        owner = {q['id']: q['business_id'] for q in read(train_q)}
        for row in bank_rows: row.setdefault('business_id', owner.get(row.get('id')))
    retriever = Retriever(bank_rows)
    retriever.leave_shop_out = LEAVE_SHOP_OUT
    grouped = defaultdict(list)
    for q in questions.values(): grouped[q['business_id']].append(q)
    started = time.monotonic()
    for index,(shop_id, qq) in enumerate(sorted(grouped.items())):
        shop = load_shop(canon_dir,shop_id,profile_dir,max(q['as_of_date'] for q in qq))
        summary = summarize(shop)
        summaries.append(dict(id=shop_id,summary=summary))
        for q in qq:
            messages = build_messages(q,shop,rulebook,retriever,summary)
            for mode,count in [('reference',1),('sample',n-1)]:
                if not count: continue
                requests.append(dict(id=json.dumps([q['id'],model,mode]), question_id=q['id'], source=model,
                                     messages=messages, n=count,temperature=.6 if THINKING else .7,max_tokens=max_tokens if THINKING else max(1024,max_tokens),
                                     extra={'top_p':.95 if THINKING else .8, 'top_k':20, 'chat_template_kwargs':{'enable_thinking':THINKING},
                                            'structured_outputs':{'json':request_schema(summary)}}))
        del shop
        progress(folder,'prepare',index+1,len(grouped),started)
    write(Path(folder)/'summaries.jsonl',summaries)
    batch = Path(folder)/'batch'; batch.mkdir(exist_ok=True)
    from llm.batch import prepare
    write(Path(folder)/'requests.jsonl',requests)
    prepare(Path(folder)/'requests.jsonl',batch)
    state = await run_batch(batch,Path(folder)/'responses.jsonl',concurrency=concurrency,
                            model=model,base_url=base_url,complete=complete)
    response_map = {r['id']:r for r in read(Path(folder)/'responses.jsonl')}
    specs = []
    for request in requests:
        response = response_map.get(request['id'])
        if response is None: continue
        for i,text in enumerate(response['choices']):
            sample_index = i if json.loads(request['id'])[-1] == 'reference' else i+1
            row = dict(id=json.dumps([request['question_id'],model,sample_index]),
                       question_id=request['question_id'],source=model,sample=sample_index,
                       temperature=request['temperature'],content=text)
            try:
                spec, repairs = parse_sample(row)
                row.update(spec=spec.model_dump(mode='json'), repairs=repairs, repair_count=len(repairs))
            except Exception as exc: row['error'] = f'{type(exc).__name__}: {exc}'
            specs.append(row)
    write(Path(folder)/'specs.jsonl',specs)
    if state['failed']: raise RuntimeError('Generation failures remain retryable; rerun the same command')


THINKING = True
LEAVE_SHOP_OUT = False


def run(split='train', stage='all', n=6, run_dir=None, data_root=DATA_ROOT, canon_dir=None,
        profile_dir=None, bank=None, calibration=None, model='qwen3-14b', workers=4,
        concurrency=32, max_tokens=2048, base_url='http://localhost:8000/v1', complete=None,
        thinking='on', limit=None, leave_shop_out=False):
    global THINKING, LEAVE_SHOP_OUT
    THINKING = thinking == 'on'
    LEAVE_SHOP_OUT = bool(leave_shop_out)
    if n<1 or workers<1 or concurrency<1: raise ValueError('n, workers, concurrency must be positive')
    data_root = Path(data_root)
    folder = Path(run_dir or ROOT/f'artifacts/runs/pipeline_{split}'); folder.mkdir(parents=True,exist_ok=True)
    canon_dir = Path(canon_dir or ROOT/'artifacts/canon')
    profile_dir = Path(profile_dir or ROOT/'artifacts/profiles')
    bank = Path(bank or ROOT/'artifacts/exemplars/bank.jsonl')
    source = split_folder(split, data_root)
    questions = {q['id']:q for q in read(source/'questions.jsonl')}
    if limit:  # deterministic subset by id hash (for experiments)
        import hashlib as _h
        keep = sorted(questions, key=lambda i: _h.md5(i.encode()).hexdigest())[:int(limit)]
        questions = {i: questions[i] for i in keep}
    if not questions: raise ValueError('No questions')
    rulebook = (source/'rulebook.md').read_text(encoding='utf-8-sig')
    # Bind resumable artifacts to their inputs; calibration alone may change at vote time.
    files = [source/'questions.jsonl',source/'rulebook.md',source/'calendar.csv']
    for shop in sorted({q['business_id'] for q in questions.values()}):
        files.extend(sorted((canon_dir/shop).glob('*')))
        files.append(profile_dir/f'{shop}.json')
    digest = hashlib.sha256()
    for path in files:
        # Content identity survives copying/restoring a checkpoint on a new sandbox.
        digest.update(str(path.relative_to(source) if path.is_relative_to(source)
                          else path.relative_to(canon_dir) if path.is_relative_to(canon_dir)
                          else path.relative_to(profile_dir)).encode())
        if path.is_file():
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024*1024), b''): digest.update(chunk)
    for package in ('engine','pipeline','llm'):
        for path in sorted((ROOT/package).glob('*.py')): digest.update(path.read_bytes())
    if bank.exists(): digest.update(bank.read_bytes())
    meta = dict(split=split,n=n,model=model,max_tokens=max_tokens,base_url=base_url,
                thinking=thinking,leave_shop_out=bool(leave_shop_out),input_hash=digest.hexdigest())
    meta_path = folder/'run.json'
    if stage in ('gen','all') and meta_path.exists() and json.loads(meta_path.read_text()) != meta:
        raise ValueError('Run inputs changed; use a new --run-dir')
    if stage in ('gen','all') or not meta_path.exists():
        temporary = meta_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(meta,indent=2)+'\n')
        temporary.replace(meta_path)
    else:  # exec/vote may replay stored specs with newer engine code; record it
        (folder/'replay.json').write_text(json.dumps(meta,indent=2)+'\n')
    if stage in ('gen','all'):
        asyncio.run(generate(folder,questions,rulebook,canon_dir,profile_dir,bank,n,model,
                             concurrency,max_tokens,base_url,complete))
    if stage in ('exec','all'):
        if not (folder/'specs.jsonl').exists(): raise ValueError('Run gen first')
        execution_stage(folder,questions,canon_dir,profile_dir,source/'calendar.csv',workers)
    if stage in ('vote','all'):
        if not (folder/'exec.jsonl').exists(): raise ValueError('Run exec first')
        calib = json.loads(Path(calibration).read_text()) if calibration else None
        if calib is not None and calib.get('split') != 'train': raise ValueError('Calibration must originate from train')
        vote_stage(folder,questions,split,n,calib)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--split',choices=list(SPLITS),required=True)
    parser.add_argument('--stage',choices=['gen','exec','vote','all'],default='all')
    parser.add_argument('--n',type=int,default=6)
    for name in ('run-dir','data-root','canon-dir','profile-dir','bank','calibration'):
        parser.add_argument('--'+name,type=Path)
    parser.add_argument('--model',default='qwen3-14b')
    parser.add_argument('--base-url',default='http://localhost:8000/v1')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--concurrency',type=int,default=32)
    parser.add_argument('--max-tokens',type=int,default=2048)
    parser.add_argument('--thinking',choices=['on','off'],default='on')
    parser.add_argument('--limit',type=int,default=None)
    parser.add_argument('--leave-shop-out',action='store_true',help='retrieve exemplars only from other shops (honest train estimates)')
    args = vars(parser.parse_args())
    if args['data_root'] is None: args['data_root'] = DATA_ROOT
    run(**args)


if __name__ == '__main__': main()
