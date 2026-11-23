"""Train-only per-question causal audit; public diagnostics never use labels."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from pipeline.common import read,train_data,evaluator
from scripts.common import ROOT,DATA_ROOT

OUT=ROOT/'artifacts/task15'
PROXIES=('biz_116','biz_105','biz_106','biz_121','biz_123')

# Reviewed baseline case positions, ordered by the stored OOF file. These are
# analysis annotations only; neither executor nor calibrator imports this file.
ANNOTATIONS={
 'period': [13,32,34,52,68,97,99,108,120,122,193,238,243,275,279,290,303,305,329],
 'unit conversion': [28,30,48,79,82,106,117,124,128,132,136,228,241,250,260,272,273,283,284],
 'base quantity': list(range(138,225)),
 'parse': [1,2,3,4,7,8,10,11,14,17,18,20,22,24,26,37,38,40,41,45,49,50,51,53,54,56,57,58,59,61,63,64,65,66,73,76,78,88,107,113,130,231,246,285,288,310,331,334],
 'entity': [74,77,80,98,103,104,110,114,135,226,227,233,235,236,237,239,252,254,258,264,271,291],
 'measure semantics': [21,25,29,31,69,81,85,86,90,92,94,100,101,109,111,115,116,118,119,127,129,249,261,263,267,268,287,298,304,307,314,319,322,323],
}
NOTES={
 'parse': ('canon builder / profiler','Mixed grouped money and decimal cells; missing mapped order clock; or non-order table discarded by order-only fill-down. Inspect retained rows, not export furniture.'),
 'base quantity': ('profiler / canon builder','Itemized order export demotes qty/name/price to extras and collapses goods_total. Promote only explicit item headers and preserve item granularity.'),
 'unit conversion': ('value-map / canon builder / engine measure','Check large/base orientation, name/code/category keys, resolved chain factor, and sold-unit versus base-unit filter. Use base-unit remainder for large packaging.'),
 'entity': ('profiler / canon builder','Missing or duplicate catalog identity/attributes; keep the populated product code when the competing barcode column is empty, or select the unique declared key with strictly better sales-reference coverage; restore skipped catalogs. Preserve genuine ambiguity.'),
 'period': ('prompt / NLU','Generated date window, weekday, comparison family or inclusive endpoint disagrees with the question. Teach rulebook periods; regenerate malformed plans.'),
 'measure semantics': ('engine measure / prompt','Debt snapshot versus historical balance, customer-count versus money, returned-order debt eligibility, missing canonical lot/stock view, or post-aggregation threshold/output format. Require semantic measure and aggregation matching the question.'),
 'LLM spec': ('prompt','Wrong/missing measure, incompatible output/group/filter, unsupported capability, or truncated/malformed generated JSON. Regenerate compact typed plans; do not infer missing information as zero.'),
}


def main():
    run=ROOT/'artifacts/runs/train_r4'
    questions,answers=train_data(run,DATA_ROOT);score=evaluator().score_single_prediction
    votes={r['id']:r for r in read(run/'pred.jsonl')}
    executions=defaultdict(list)
    for row in read(run/'exec.jsonl'):executions[row['question_id']].append(row)
    rows=[]
    for pred in read(run/'pred_train_oof.jsonl'):
        q=questions[pred['id']]
        if q['business_id'] not in PROXIES or score(pred,answers[pred['id']])==1:continue
        samples=executions[pred['id']]
        vote=votes[pred['id']]
        rows.append(dict(vote_share=vote['features']['vote_share'],candidate=vote['candidate'],
            candidate_train_score=score(vote['candidate'],answers[pred['id']]),id=pred['id'],shop=q['business_id'],question=q['question'],
            prediction=pred,gold=answers[pred['id']],status='abstain' if pred['type']=='abstain' else 'wrong',
            measures=dict(Counter(r.get('spec',{}).get('measure','invalid') for r in samples)),
            errors=dict(Counter(r.get('error') for r in samples if r.get('error')))))
    # Start with the broad itemized-export cause, then the more specific reviewed
    # window/spec exceptions. All other cases retain the explicit LLM category.
    categories={i:'LLM spec' for i in range(len(rows))}
    for category in ('base quantity','parse','unit conversion','entity','measure semantics','period'):
        for i in ANNOTATIONS[category]: categories[i]=category
    for i in [152,155,156,159,163,171,175,177,186,188,195,202,204,210,217]:categories[i]='LLM spec'
    for i in [162,197]:categories[i]='unit conversion'
    # Prefer the observed first failing boundary over the wording of a unit
    # question: duplicate product identities fail before conversion executes.
    for i in [79,82,106,117,124,128,132,136]: categories[i]='entity'
    for i in [241,247,273,283,284]: categories[i]='period'
    for i in [230,242,244,248,269,274,280,289,306,332]: categories[i]='measure semantics'
    lines=['# TASK 15 per-question train proxy audit','','Every baseline wrong/abstained OOF question is included. Primary causes are reviewed hypotheses; coexisting data and plan defects can prevent recovery. Before/after outcomes in the results report test the repairs, not all hypotheses. No public labels are loaded.','',
        '| Shop | Question ID | Baseline | Primary cause | Evidence / generic repair layer |','|---|---|---|---|---|']
    for i,row in enumerate(rows):
        cause=categories[i];layer,note=NOTES[cause]
        row.update(primary_cause=cause,fix_layer=layer,mechanism=note)
        evidence='; '.join(row['errors']) or 'Generated measures: '+', '.join(row['measures'])
        if row['status']=='abstain' and row['candidate_train_score']==1:
            evidence += f"; correct candidate withheld by LOSO calibration (vote share {row['vote_share']})"
            row['secondary_cause']='calibration withholding'
            row['mechanism'] += ' Correct candidate was withheld; train-only OOF quality calibration is the tested remedy.'
        row['evidence']=evidence
        lines.append(f"| {row['shop']} | {row['id']} | {row['status']} | {cause} | {evidence.replace('|','/')} → {layer} |")
    (OUT/'proxy_audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    lines += ['', '## Generic remedy by cause', '']
    lines += [f'- **{cause}** ({layer}): {note}' for cause,(layer,note) in NOTES.items()]
    (ROOT/'docs/TASK_15_proxy_audit.md').write_text('\n'.join(lines)+'\n')
    summary={s:dict(Counter(r['primary_cause'] for r in rows if r['shop']==s)) for s in PROXIES}
    (OUT/'proxy_causes.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
