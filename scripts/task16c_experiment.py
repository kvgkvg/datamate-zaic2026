"""Sequential train-only convention ablations and evidence-gate replay.

All experiment profiles/canon are isolated. Large shops use archived executions
only; no model generation or public scoring is performed.
"""
import argparse
from copy import deepcopy
from collections import defaultdict
import gc
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time
import traceback

from canon.profile import Profile, Conventions
from canon.builder import build, save_tables, json_default
import canon.conventions  # Pin original semantics for a running diagnosis.
from canon.convention_io import collect_sample, SECTIONS
from canon.evidence import mapped_frames, write_gate_report
from canon.validate import validate, write_report
from scripts.common import ROOT, DATA_ROOT
from scripts.inventory import read_shop, load_inventory
from pipeline.common import read, write, train_data, evaluator
from pipeline.run import vote_stage
from pipeline.execution import isolated_shop
from pipeline.calibrate import calibrate

OUT = ROOT/'artifacts/task16c'
BASE = ROOT/'artifacts/runs/train_r4x10_t16_cachedprof'
BAD = ROOT/'artifacts/runs/train_r4x10_t16'
PROFILES = ROOT/'artifacts/profiles_t16_llm'
CLOUD = {'biz_124','dev_006'}  # Resource exclusions specified in TASK 16c.


def dump(path, obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=json_default)+'\n')


def score_stats(predictions, questions, answers):
    score=evaluator().score_single_prediction
    grouped=defaultdict(list)
    for p in predictions: grouped[questions[p['id']]['business_id']].append(score(p,answers[p['id']]))
    return dict(pa=sum(sum(v) for v in grouped.values())/sum(map(len,grouped.values())),
                shops={s:sum(v)/len(v) for s,v in grouped.items()})


def deduplicate_specs(specs, questions):
    """Memoize deterministic calls within each question, preserving all votes.

    The engine never reads params.reason; capability_measure is read only by
    unanswerable. All other fields, parsed repairs, and NLU changes stay in the
    key. Original specs and every sample's execution metadata are preserved.
    """
    from nlu.integration import parse_question_sample
    representatives=[]; lookup={}; identities={}; ignored={}
    for row in specs:
        try:
            spec, repairs, changes=parse_question_sample(row,questions[row['question_id']])
            query=spec.model_dump(mode='json')
            fields=['reason']+(['capability_measure'] if spec.measure != 'unanswerable' else [])
            ignored[row['id']]={k:query['params'][k] for k in fields if k in query['params']}
            for field in fields:query['params'].pop(field,None)
            key=json.dumps([row['question_id'],query,repairs,changes],sort_keys=True,ensure_ascii=False)
        except Exception:
            key=json.dumps([row['question_id'],row.get('content'),row.get('spec')],sort_keys=True,ensure_ascii=False)
            ignored[row['id']]={}
        if key not in lookup:
            lookup[key]=row['id'];representatives.append(row)
        identities[row['id']]=lookup[key]
    return representatives,identities,ignored


def execute_memoized(task):
    representatives,identities,ignored=deduplicate_specs(task[1],task[2])
    results={r['id']:r for r in isolated_shop((task[0],representatives,*task[2:]))}
    rows=[]
    for row in task[1]:
        result=deepcopy(results[identities[row['id']]])
        result.update(id=row['id'],source=row['source'])
        if result.get('spec'):
            params=result['spec']['params']
            params.pop('reason',None)
            if result['spec']['measure']!='unanswerable':params.pop('capability_measure',None)
            params.update(ignored[row['id']])
        rows.append(result)
    return rows,len(representatives)


def build_from_mapped(profile, mapped, metadata, readme):
    """Consume verified pre-convention frames; no second raw/mapped copy.

    Mapping has no convention dependency. Replay all later canonical steps and
    restore mapping diagnostics/extension descriptions exactly. Reject stale
    profile inputs rather than guessing. Only this experiment patches _mapped.
    """
    import canon.builder as builder
    original=builder._mapped
    def cached(p, table, frames, metrics, money_scale=1):
        identity=p.model_dump(exclude={'conventions','confidence','extra_columns','convention_decisions'})
        if identity != metadata['identity']:raise ValueError('Mapped-frame profile identity changed')
        details=metadata['tables'][table.name]
        metrics.extend(deepcopy(details['metrics']))
        p.extra_columns[table.name]=deepcopy(details['descriptions'])
        return mapped.pop(table.name)
    builder._mapped=cached
    try:return build(profile,{},readme=readme)
    finally:builder._mapped=original


def replay(shop, profile, raw, readme, label, questions, specs, *, mapping=None):
    folder=OUT/f'canon_{label}'/shop
    tables,diag=build_from_mapped(profile,*mapping,readme) if mapping is not None else build(profile,raw,readme=readme)
    save_tables(tables,diag,profile,folder)
    report=validate(profile,tables,diag)
    dump(OUT/'build_reports'/label/f'{shop}.json',report)
    profile_dir=OUT/f'profiles_{label}'; profile_dir.mkdir(exist_ok=True)
    (profile_dir/f'{shop}.json').write_text(profile.model_dump_json(indent=2)+'\n')
    write_report(report,profile_dir/f'{shop}.report.md')
    del tables; gc.collect()
    task=(shop,specs,questions,str(folder.parent),str(profile_dir),str(DATA_ROOT/'train/calendar.csv'))
    rows,unique_calls=execute_memoized(task)
    dump(OUT/'execution_receipts'/label/f'{shop}.json',dict(samples=len(specs),unique_calls=unique_calls,method='question + parsed spec + repairs + NLU changes; ignored non-semantic reason and non-unanswerable capability_measure'))
    write(OUT/'executions'/label/f'{shop}.jsonl',rows)
    return rows


def evaluate(label, executions, questions, answers):
    folder=OUT/'runs'/label; folder.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(BASE/'run.json',folder/'run.json')
    shutil.copyfile(BASE/'specs.jsonl',folder/'specs.jsonl')
    write(folder/'exec.jsonl',executions)
    vote_stage(folder,questions,'train',10)
    cal=calibrate(folder)
    stats=score_stats(read(folder/'pred_train_oof.jsonl'),questions,answers)
    stats['model']=cal['model'];dump(folder/'stats.json',stats)
    return stats


def ensure_inventory_link(out=OUT, source=ROOT/'artifacts/inventory'):
    out.mkdir(parents=True,exist_ok=True)
    inventory=out/'inventory'
    if not inventory.exists(): inventory.symlink_to(source,target_is_directory=True)


def setup():
    ensure_inventory_link()
    questions,answers=train_data(BASE,DATA_ROOT)
    specs=read(BASE/'specs.jsonl'); byshop=defaultdict(list)
    assert (BASE/'specs.jsonl').read_bytes()==(BAD/'specs.jsonl').read_bytes()
    for r in specs: byshop[questions[r['question_id']]['business_id']].append(r)
    return questions,answers,byshop


def diagnose():
    # Freeze the destructive pre-gate classification behavior for attribution.
    # Keep the fixed validator: its empty-series guard changes no answers.
    # This is read-only access to the user's requested base, not a checkout.
    import canon.builder
    import canon.conventions
    for module in (canon.builder, canon.conventions):
        name=module.__name__.replace('.', '/')+'.py'
        source=subprocess.run(['git','show','0762aff:'+name],cwd=ROOT,check=True,capture_output=True,text=True).stdout
        exec(compile(source,'0762aff:'+name,'exec'),module.__dict__)
    global build
    build=canon.builder.build
    questions,answers,byshop=setup()
    before=score_stats(read(BASE/'pred_train_oof.jsonl'),questions,answers)
    after=score_stats(read(BAD/'pred_train_oof.jsonl'),questions,answers)
    affected=[s for s in before['shops'] if after['shops'][s]<before['shops'][s]-1e-10]
    dump(OUT/'diagnosis.json',dict(before=before,after=after,affected=affected))
    bad_exec=read(BAD/'exec.jsonl'); replacements={section:{} for section in SECTIONS}
    for shop in sorted(affected):
        if shop in CLOUD: continue
        p=Profile.model_validate_json((PROFILES/f'{shop}.json').read_text())
        raw=read_shop(DATA_ROOT/'train/data'/shop)
        inv=load_inventory(ROOT/f'artifacts/inventory/{shop}.json');readme=inv['readme']
        qq={r['question_id']:questions[r['question_id']] for r in byshop[shop]}
        for section in SECTIONS:
            if not getattr(p.conventions,section): continue
            label='without_'+section; cache=OUT/'executions'/label/f'{shop}.jsonl'
            if cache.exists(): rows=read(cache)
            else:
                candidate=p.model_copy(deep=True)
                setattr(candidate.conventions,section,getattr(Conventions(),section))
                try: rows=replay(shop,candidate,raw,readme,label,qq,byshop[shop])
                except Exception:
                    (OUT/f'{shop}_{label}_traceback.txt').write_text(traceback.format_exc())
                    # Failed rebuild is an unavailable intervention, never cached-canon success.
                    continue
            replacements[section][shop]=rows
            print('completed ablation',shop,section,flush=True)
        del raw;gc.collect()
    configurations={}
    for section,shops in replacements.items():
        rows=[r for r in bad_exec if questions[r['question_id']]['business_id'] not in shops]
        rows += [r for xs in shops.values() for r in xs]
        stats=evaluate('ablate_'+section,rows,questions,answers)
        configurations[section]=dict(stats=stats,replayed_shops=sorted(shops))
    dump(OUT/'ablation_results.json',configurations)


def execution_signature(profile):
    # Saved descriptions/decision logs are reporting metadata. Keep every
    # other profile input, including confidence, in exact cache identity.
    return profile.shop,json.dumps(profile.model_dump(exclude={'extra_columns','convention_decisions'}),sort_keys=True)


def gate(shops=None):
    questions,answers,byshop=setup()
    baseline=read(BASE/'exec.jsonl'); replacements={}; accepted={}; cloud=[]
    if shops is not None:
        previous=json.loads((OUT/'gate_results.json').read_text())
        accepted=previous['accepted'];cloud=previous['cloud']
        replacements={s:read(OUT/'executions/gated'/f'{s}.jsonl') for s in previous['replayed_shops']}

    for path in sorted(PROFILES.glob('*.json')):
        if path.name.endswith('.report.json'): continue
        p=Profile.model_validate_json(path.read_text()); shop=p.shop
        if shops is not None and shop not in shops:continue
        if shop in CLOUD: cloud.append(shop);continue
        inv=load_inventory(ROOT/f'artifacts/inventory/{shop}.json')
        decisions=[]
        had_declarations=any(p.conventions.model_dump().values())
        mapped=None;mapping_metadata=None
        if had_declarations:
            raw=read_shop(DATA_ROOT/inv['split']/'data'/shop)
            mapped,mapping_metadata=mapped_frames(p,raw,inv['readme'],metadata=True)
            del raw;gc.collect()
            from canon.repair import repair_profile
            reference_profile,_=repair_profile(p,inv['readme'])
            try: result,_=collect_sample(p.conventions.model_dump(),p,frames=mapped,decisions=decisions,reference_profile=reference_profile)
            except ValueError: result=Conventions().model_dump()
        else: result=Conventions().model_dump()
        p.conventions=Conventions.model_validate(result);p.convention_decisions=decisions
        folder=OUT/'profiles_gated';folder.mkdir(exist_ok=True)
        previous=folder/path.name
        compatible=previous.exists() and execution_signature(Profile.model_validate_json(previous.read_text())) == execution_signature(p)
        cache=OUT/'executions/gated'/f'{shop}.jsonl'
        if cache.exists() and not compatible:
            invalidated=OUT/'invalidated_gate_entries'/cache.name
            invalidated.parent.mkdir(exist_ok=True);shutil.move(cache,invalidated)
        previous.write_text(p.model_dump_json(indent=2)+'\n')
        write_gate_report(p,folder/f'{shop}.conventions.md')
        dump(OUT/'gate_decisions'/f'{shop}.json',decisions)
        accepted[shop]={s:bool(v) for s,v in result.items()}
        if shop in byshop:
            qq={r['question_id']:questions[r['question_id']] for r in byshop[shop]}
            # Rebuild and replay all train shops with existing nonempty declarations,
            # even when gates remove every declaration, proving the fallback.
            if had_declarations:
                cache=OUT/'executions/gated'/f'{shop}.jsonl'
                replacements[shop]=read(cache) if cache.exists() else replay(shop,p,None,inv['readme'],'gated',qq,byshop[shop],mapping=(mapped,mapping_metadata))
        elif had_declarations:
            tables,diag=build_from_mapped(p,mapped,mapping_metadata,inv['readme']);save_tables(tables,diag,p,OUT/'canon_gated'/shop)
            dump(OUT/'build_reports/gated'/f'{shop}.json',validate(p,tables,diag));del tables
        del mapped,mapping_metadata;gc.collect()
        print('gated',shop,accepted[shop],flush=True)
    rows=[r for r in baseline if questions[r['question_id']]['business_id'] not in replacements]
    rows += [r for xs in replacements.values() for r in xs]
    stats=evaluate('gated_all',rows,questions,answers)
    dump(OUT/'gate_results.json',dict(stats=stats,accepted=accepted,cloud=cloud,replayed_shops=sorted(replacements)))


def select():
    questions,answers,byshop=setup();baseline=read(BASE/'exec.jsonl')
    none=evaluate('sections_none',baseline,questions,answers)
    gate_result=json.loads((OUT/'gate_results.json').read_text())
    sections=[s for s in SECTIONS if any(v[s] for shop,v in gate_result['accepted'].items() if shop in byshop)]
    current=[];best=none['pa'];results=[dict(sections=[],**none)]
    # Measure each gated section alone before ordering incremental additions.
    singles={}
    execution_cache={}
    for folder in OUT.glob('profiles_*'):
        label=folder.name.removeprefix('profiles_')
        if label != 'gated' and not label.startswith(('only_','plus_')):continue
        for path in folder.glob('*.json'):
            if path.name.endswith('.report.json'):continue
            p=Profile.model_validate_json(path.read_text())
            cached=OUT/'executions'/label/f'{p.shop}.jsonl'
            if cached.exists():execution_cache[execution_signature(p)]=cached
    def configuration(enabled,label):
        replacement={}
        for shop in sorted(byshop):
            path=OUT/'profiles_gated'/f'{shop}.json'
            if not path.exists():continue
            p=Profile.model_validate_json(path.read_text())
            if not any(getattr(p.conventions,s) for s in enabled):continue
            p.conventions=Conventions.model_validate({s:getattr(p.conventions,s) for s in enabled})
            signature=execution_signature(p)
            if signature in execution_cache:
                replacement[shop]=read(execution_cache[signature])
                continue
            inv=load_inventory(ROOT/f'artifacts/inventory/{shop}.json')
            raw=read_shop(DATA_ROOT/'train/data'/shop)
            qq={r['question_id']:questions[r['question_id']] for r in byshop[shop]}
            replacement[shop]=replay(shop,p,raw,inv['readme'],label,qq,byshop[shop]);del raw;gc.collect()
            execution_cache[signature]=OUT/'executions'/label/f'{shop}.jsonl'
        rows=[r for r in baseline if questions[r['question_id']]['business_id'] not in replacement]
        rows += [r for xs in replacement.values() for r in xs]
        return evaluate(label,rows,questions,answers)
    for s in sections: singles[s]=configuration([s],'only_'+s)
    for s in sorted(sections,key=lambda s:(-singles[s]['pa'],s)):
        proposed=current+[s]
        stats=singles[s] if len(proposed)==1 else configuration(proposed,'plus_'+'_'.join(proposed))
        keep=stats['pa']>=best and stats['pa']>=.667
        results.append(dict(sections=proposed,kept=keep,**stats))
        if keep:current=proposed;best=stats['pa']
    if best<.667: current=[];best=none['pa']
    dump(OUT/'selection.json',dict(single_sections=singles,configurations=results,final_sections=current,final_pa=best,
        note='Cloud-excluded shops retain pre-T16 executions; no claim about their gated rebuild.'))
    dump(OUT/'section_policy.json',dict(enabled_sections=current,train_oof_pa=best))
    selected=OUT/'profiles_selected';selected.mkdir(exist_ok=True)
    for path in sorted(PROFILES.glob('*.json')):
        if path.name.endswith('.report.json'):continue
        gated=OUT/'profiles_gated'/path.name
        p=Profile.model_validate_json((gated if gated.exists() else path).read_text())
        p.conventions=Conventions.model_validate({s:getattr(p.conventions,s) for s in current} if gated.exists() else {})
        (selected/path.name).write_text(p.model_dump_json(indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['diagnose','gate','select']);parser.add_argument('--shops',help='gate only: refresh a comma-separated subset of completed shop profiles');args=parser.parse_args()
    OUT.mkdir(exist_ok=True);start=time.monotonic()
    if args.shops and args.phase!='gate':parser.error('--shops requires gate')
    if args.phase=='gate':gate(set(args.shops.split(',')) if args.shops else None)
    else:globals()[args.phase]()
    dump(OUT/f'{args.phase}_elapsed.json',dict(elapsed_s=time.monotonic()-start))

if __name__=='__main__':main()
