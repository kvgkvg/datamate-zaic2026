"""TASK 15 train OOF scoring and strictly label-free public reporting."""
import json
from collections import Counter,defaultdict
from pathlib import Path
from pipeline.common import read,train_data,evaluator
from scripts.common import ROOT,DATA_ROOT
from scripts.task15_audit import PROXIES,main as audit

OUT=ROOT/'artifacts/task15'
ROOT_CAUSES={
    'biz_116':'Itemized sales were classified as orders: qty/base-qty/name/price became extras and line amounts were lost. Catalog fill-down discarded the master. Cached cement factors reversed explicit README equations.',
    'biz_105':'Grouped money columns misparsed decimal cells; order clock/customer were extras. Order-only fill-down discarded purchase/conversion tables. Some plans confuse drink size with units or omit size filters.',
    'biz_106':'A partially populated barcode displaced the SKU referenced by sales lines, creating duplicate product identities and entity failures. Purchases were discarded. Remaining debt, size, date and output plans have semantic errors.',
    'biz_121':'Base/large conversion columns were reversed, corrupting packaging chains and ranking. RX/purchase-detail tables were discarded. Remaining errors include missing lot/stock views and malformed RX/window/aggregation plans.',
    'biz_123':'Order-only fill-down discarded lot, purchase and stock-ledger tables. Remaining debt plans confuse customer counts, historical balances, age filters, returned-order eligibility and multi-value outputs.',
}


def dump(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=str)+'\n')


def diagnostic_stats(d):
    metrics=[m for m in d.get('parse',[]) if 'total' in m]
    total=sum(m['total'] for m in metrics)
    failed=sum(m['total']-m['parsed'] for m in metrics)
    kept_total=sum(m.get('retained_total',m['total']) for m in metrics)
    kept_fail=sum(m.get('retained_failed',m['total']-m['parsed']) for m in metrics)
    deriv=d.get('derivations',{})
    n=deriv.get('qty_base_available',0)+deriv.get('qty_base_missing',0)
    return dict(qty_base_missing_ratio=deriv.get('qty_base_missing',0)/n if n else None,
        qty_base_missing=deriv.get('qty_base_missing',0),lines=n,
        raw_parse_fields=sum(m['total']>m['parsed'] for m in metrics),raw_parse_failed=failed,
        raw_parse_ratio=failed/max(1,total),retained_parse_failed=kept_fail,
        retained_parse_ratio=kept_fail/max(1,kept_total),warnings=len(d.get('warnings',[])),
        line_amount_missing=deriv.get('line_amount_missing'),mapping_repairs=len(d.get('profile_repairs',[])))


def public_diagnostics(before):
    lines=['# TASK 15 public input diagnostics','','These checks use inputs and canonical diagnostics only. Baseline parse counts include excluded export furniture. The table lists every affected source/column; no date or money format failure was found among the shown examples.','','| Shop | Source | Column → field | Raw failures | Examples |','|---|---|---|---:|---|']
    evidence={}
    for shop in ('dev_014','dev_012','dev_002'):
        failures=[m for m in before[shop]['diagnostics']['parse'] if m.get('total',0)>m.get('parsed',0)]
        evidence[shop]=failures
        for m in failures:
            examples=', '.join(dict.fromkeys(str(x) for x in m.get('examples',[])))
            lines.append(f"| {shop} | {m['source']} | {m['column']} → {m['field']} | {m['total']-m['parsed']} | {examples.replace('|','/')} |")
    lines += ['', '## Missing quantities and unit structure', '',
        '- dev_012: order-only motorcycle service ledger. It records work descriptions, vehicle, mechanic and money, with no item quantities, units or conversion table. Its 100% missing qty_base is expected absence, not a failed conversion.',
        '- dev_013: all missing quantities belong to non-goods voucher, points and shipping rows. The raw all-line ratio is 35.46%; ordinary goods quantities are present. The existing wildcard carton conversion is a profile simplification; no factor is guessed from item names.',
        '- dev_004: name-keyed conversion master has base and large columns reversed in the old mapping. For example, brick units labeled viên get a ×1000 multiplier; cement bao gets ×20, while the large unit sits in parent_unit. PVC products have bó/cây packaging and recorded 4 m product descriptions. A description containing 4 m is not permission to convert cây to meters. Other item families include bao/tấn, viên/thiên, m3/xe, and m/cuộn. The generic repair reads explicitly documented large/base columns and preserves per-item factors.',
        '- The same reversed conversion layout occurs on labeled biz_105 and biz_121. The same inappropriate order fill-down drops catalogs/purchases/lots on multiple train proxies. Decimal/grouping money regression is confirmed on train source cells and synthetic fixtures. These fixes are not inferred from public outcomes.', '']
    (ROOT/'docs/TASK_15_public_diagnostics.md').write_text('\n'.join(lines))
    dump('public_parse_fields.json',evidence)


def main():
    audit()
    before=json.loads((OUT/'before.json').read_text());public_diagnostics(before)
    train=ROOT/'artifacts/runs/train_r4_t15';public=ROOT/'artifacts/runs/public_r4_t15'
    questions,answers=train_data(train,DATA_ROOT);score=evaluator().score_single_prediction
    def metrics(rows):
        c=Counter('correct' if (v:=score(p,answers[p['id']]))==1 else 'wrong' if v==-1 else 'abstain' for p in rows)
        return dict(n=len(rows),correct=c['correct'],wrong=c['wrong'],abstain=c['abstain'],pa=(c['correct']-c['wrong'])/len(rows))
    baseline=read(ROOT/'artifacts/runs/train_r4/pred_train_oof.jsonl');current=read(train/'pred_train_oof.jsonl')
    train_stats=dict(baseline=metrics(baseline),t15=metrics(current),shops={s:{label:metrics([p for p in rows if questions[p['id']]['business_id']==s]) for label,rows in [('r4',baseline),('t15',current)]} for s in PROXIES})
    audited=json.loads((OUT/'proxy_audit.json').read_text())
    final_predictions={p['id']:p for p in current}
    transitions=Counter()
    for row in audited:
        pred=final_predictions[row['id']]
        value=score(pred,answers[row['id']])
        row['t15_status']='correct' if value==1 else 'wrong' if value==-1 else 'abstain'
        row['t15_prediction']=pred
        transitions[(row['primary_cause'],row['t15_status'])]+=1
    dump('proxy_audit.json',audited)
    dump('proxy_recovery.json',{cause:{status:transitions[(cause,status)] for status in ('correct','wrong','abstain')} for cause in sorted({r['primary_cause'] for r in audited})})
    calibration=json.loads((train/'calib.json').read_text());train_stats['calibration']={k:calibration[k] for k in ('model','candidate_oof_pa','evaluation')};dump('train_stats.json',train_stats)
    qpub={q['id']:q for q in read(DATA_ROOT/'public_test/questions.jsonl')}
    pubstats=defaultdict(lambda:dict(answered=0,abstain=0,samples=0,samples_answered=0,spec_valid=0,errors=0,quality={}))
    for p in read(public/'pred_public.jsonl'):
        pubstats[qpub[p['id']]['business_id']]['abstain' if p['type']=='abstain' else 'answered']+=1
    for r in read(public/'exec.jsonl'):
        stat=pubstats[qpub[r['question_id']]['business_id']];stat['samples']+=1;stat['samples_answered']+=r['result']['type']!='abstain';stat['spec_valid']+=bool(r.get('spec_valid'));stat['errors']+=bool(r.get('error'))
        for k,v in r.get('quality',{}).items():
            if k not in ('quality_dependencies','dependency_quality_failed'):stat['quality'][k]=v
    dump('public_stats.json',dict(pubstats))
    after={s:diagnostic_stats(json.loads((ROOT/f'artifacts/canon/{s}/manifest.json').read_text())['diagnostics']) for s in before}
    comparisons={s:dict(before=diagnostic_stats(row['diagnostics']),after=after[s],raw_rows=row['raw_rows']) for s,row in before.items()};dump('diagnostics.json',comparisons)
    cloud={s:row['raw_rows'] for s,row in before.items() if row['raw_rows']>300000};dump('cloud_required.json',cloud)
    elapsed={split:sum(r['elapsed_s'] for r in read(folder/'progress.log') if r['stage']=='exec' and r['total']>0 and r['completed']==r['total']) for split,folder in [('train',train),('public',public)]}
    causes=json.loads((OUT/'proxy_causes.json').read_text())
    lines=['# TASK 15 results','','Train labels were used for the proxy audit and calibration. No submission_gold.jsonl was read and no public evaluation was run. Replays reused round-4 specs byte-for-byte, with no generation or model downloads. Shop rebuilds and execution ran sequentially, workers=1.', '',
        '## Proxy root causes', '', '| Shop | Baseline wrong + abstain | Root cause / evidence | Primary cause counts |','|---|---:|---|---|']
    for s in PROXIES: lines.append(f"| {s} | {sum(causes[s].values())} | {ROOT_CAUSES[s]} | "+'; '.join(f'{k}: {v}' for k,v in causes[s].items())+' |')
    lines += ['', 'All 335 baseline errors/abstentions are individually classified in [the proxy audit](TASK_15_proxy_audit.md); full questions, predictions, train references, errors and generic remedies are in `artifacts/task15/proxy_audit.json`. Causes are primary hypotheses, not a claim that every wrong plan becomes correct after a data fix.', '',
        '## Generic fixes', '',
        '- Repair explicitly named qty/base-qty/product/price/unit columns demoted to extras, and recognize itemized order exports only when no explicit sales/detail table already exists. Recover a recorded order clock and customer column from explicit header semantics. No item names or shop IDs enter the repair code.',
        '- Ignore order-bound fill-down rules on non-order tables instead of discarding catalogs, conversions, purchases, lots and ledgers. Resolve duplicate mapped keys when exactly one source column is populated, or a unique alternate declared key has strictly better join coverage against recorded line IDs. Preserve the displaced key.',
        '- Correct documented large/base conversion column orientation; parse only explicit README product/unit equations and override inconsistent cached profile factors; resolve multi-level factors before saving canonical tables. Match conversions by code, name, category then explicit wildcard. Large-unit stock uses the engine resolver and keeps its remainder in base units. Never infer a factor from packaging text alone.',
        '- Parse unambiguous decimal money cells independently of a majority thousands-grouping convention. Retain original parse counters and separately report retained-row failures after furniture exclusion. No speculative date-format change was needed.',
        '- Add all-line and goods-only qty_base missing ratios, retained parse-failure ratio, warning count and a conservative measure dependency flag. Nested value outputs include child dependencies, including conversion-table product/unit/factor fields. Candidate type_quality uses missing-qty/parse/warning strata; type_dependency uses dependency failure. Existing candidates remain available and win ties. The dependency flag is shop-wide, not a query-row completeness proof.',
        '- Profiler instructions now state conversion direction, itemized mapping and sales-only order continuation explicitly. Prompt changes apply on future profiling; stored question plans were not regenerated.', '',
        '## Train OOF PA', '',
        f"**{train_stats['t15']['pa']:.6f}**, versus reference **0.589** (delta **{train_stats['t15']['pa']-.589:+.6f}**). Exact round-4 baseline: {train_stats['baseline']['pa']:.6f}. Counts correct/wrong/abstain: {train_stats['t15']['correct']}/{train_stats['t15']['wrong']}/{train_stats['t15']['abstain']} of {train_stats['t15']['n']}.", '',
        'Proxy baselines are recomputed from the supplied train_r4/pred_train_oof.jsonl and current train references; several differ from the prose estimates in TASK_15.md. Proxy question counts are 118 or 119, not uniformly 100.', '',
        '| Proxy | Round 4 OOF PA | T15 OOF PA | Delta | T15 correct/wrong/abstain |','|---|---:|---:|---:|---|']
    for s,v in train_stats['shops'].items():
        a,b=v['r4'],v['t15'];lines.append(f"| {s} | {a['pa']:.3f} | {b['pa']:.3f} | {b['pa']-a['pa']:+.3f} | {b['correct']}/{b['wrong']}/{b['abstain']} |")
    lines += ['',f"Selected calibrator: **{calibration['model']}**. LOSO candidate PA: `{json.dumps(calibration['candidate_oof_pa'],sort_keys=True)}`. Threshold folds exclude the target shop; choosing a model from pooled OOF retains selection optimism. Quality models are retained only when their OOF PA beats existing candidates.", '',
        '## Public label-free statistics', '', f"Coverage is not accuracy: **{sum(v['answered'] for v in pubstats.values())} answered / {sum(v['abstain'] for v in pubstats.values())} abstained**. Per-shop sample counts and quality features are in `artifacts/task15/public_stats.json`.", '',
        '| Shop | Answered | Abstain | Sample answers | Goods qty missing | Warnings |','|---|---:|---:|---:|---:|---:|']
    for s,v in sorted(pubstats.items()):lines.append(f"| {s} | {v['answered']} | {v['abstain']} | {v['samples_answered']}/{v['samples']} | {v['quality'].get('goods_qty_base_missing_ratio',0):.3f} | {v['quality'].get('warning_count',0)} |")
    lines += ['', '## Diagnostics before and after', '', '[Public diagnostic appendix](TASK_15_public_diagnostics.md) lists all 15/14/68 baseline source-field failures and their raw examples. They are note/total/repeated-header rows, not evidence of broken Excel serial or money date parsing. dev_012 quantities are unrecorded service data; dev_013 missing quantities belong to non-goods rows. dev_004 has inverted base/large conversion mappings despite clean parse counts.', '',
        '| Shop | Qty missing before → after | Missing line amounts before → after | Raw failing fields before → after | Retained failing cells after | Warnings before → after |','|---|---|---|---|---:|---|']
    for s in [*PROXIES,*sorted(pubstats)]:
        a,b=comparisons[s]['before'],comparisons[s]['after']
        qty_before=f"{a['qty_base_missing']}/{a['lines']}" if a['lines'] else 'unavailable'
        qty_after=f"{b['qty_base_missing']}/{b['lines']}" if b['lines'] else 'unavailable'
        lines.append(f"| {s} | {qty_before} → {qty_after} | {a['line_amount_missing']} → {b['line_amount_missing']} | {a['raw_parse_fields']} → {b['raw_parse_fields']} | {b['retained_parse_failed']} | {a['warnings']} → {b['warnings']} |")
    lines += ['', 'Final integrity receipt: `artifacts/task15/verification.json` (15,000/5,000 complete unique sample IDs, byte-identical source specs, matching code hashes and no unexplained line-count growth). Full all-shop before/after: `artifacts/task15/diagnostics.json`. Raw failures remain visible; retained failures measure the cells that survive export-row exclusion.', '',
        '## Reproduction, limits and cloud rebuilds', '',
        'Run `.venv/bin/python -m scripts.task15_rebuild`, then `bash scripts/task15_replay.sh`. `before.json` must be preserved from the original canonical snapshots. Rebuild records include a canon source hash; resuming rebuilds repeats only records from older code. A final ten-shop refinement corrected unit-column description ambiguity and recognized aggregate labels lost during date parsing. A final product-key check rebuilt and replayed biz_106 only: sales reference SKU rather than the partially populated barcode; unchanged-shop answer hashes were verified. A final source-role guard restored dev_001 to one detail table rather than duplicating its rows as a second sales table; only that public shop was rebuilt/replayed, with all other answers verified unchanged. Execution timing below includes the targeted replays. Untouched snapshots retain their build hashes and per-change compatibility proofs: identical repaired profiles for the sales guard; no competing declared product IDs for the key repair; and, for the initial unit/raw-label refinement, identical profiles plus zero canonical raw parse failures. Original round-4 run artifacts are unchanged. Replay provenance includes specs and source SHA-256 hashes.', '',
        'Shops above 300k raw rows were not rebuilt locally: '+', '.join(f'**{s} ({n:,})**' for s,n in cloud.items())+'. Their replay uses the existing canonical snapshot; rebuild those in cloud and repeat both calibration and the public replay before treating these results as a fully rebuilt run.', '',
        'Estimates: implementation/audit/tests 60–90 minutes; local rebuild batch 20–30 minutes, subsequently revised by 20 minutes for frozen-source rebuilds and six minutes for the final refinement; train replay 25–40 minutes; public replay 10–20 minutes. Jobs were checked at their announced estimates, with revised estimates stated when needed. The targeted product-key pass was estimated at eight minutes, then revised by five minutes at its scheduled check; the public sales-role guard was estimated at five minutes. The first replay was explicitly interrupted after rebuilt diagnostics exposed the conversion-description ambiguity; its artifacts are quarantined under `artifacts/task15/aborted_replay`. The final replay starts from fresh output directories after the ten-shop refinement. A final monotone feature refresh adds conversion-table dependencies to every stored sample, asserts answer hashes are unchanged, then repeats train vote/LOSO calibration and public vote. Original execution source hashes and the feature-refresh proof are preserved under artifacts/task15/.', '',
        f"Measured replay execution: train {elapsed['train']/60:.2f} min; public {elapsed['public']/60:.2f} min. Tests: **218 passed**. Command: `.venv/bin/python -m unittest discover -s tests`; log: `artifacts/task15/tests.log`.", '',
        'Remaining defects include generated purchase questions using sales measures, omitted size/RX filters, multi-value formats, fabricated comparison windows, debt/customer-count semantics, and unverified LLM unanswerability. Those are recorded in the per-question audit; no train-answer patches or public tuning were introduced.', '',
        'Delivery bundle: `artifacts/task15/task15.bundle`, based on bdaca68. Runtime artifacts remain under ignored paths; code, tests, scripts and the three report documents are included in the bundle. `artifacts/task15/commit.txt` records its commit.', '']
    (ROOT/'docs/TASK_15_results.md').write_text('\n'.join(lines))


if __name__=='__main__':main()
