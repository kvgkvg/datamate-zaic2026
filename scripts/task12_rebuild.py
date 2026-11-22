"""Bounded sequential rebuild; retain before/after embedded-export comparisons."""
import gc
import json
from collections import Counter
from pathlib import Path
import pandas as pd
import numpy as np
from scripts.common import ROOT, DATA_ROOT
from canon.builder import build_shop, load_tables
from canon.profile import Profile

OUT=ROOT/'artifacts/task12'


def daily(tables):
    orders=tables['orders'].copy()
    orders['_date']=pd.to_datetime(orders.get('order_date'),errors='coerce').dt.strftime('%Y-%m-%d')
    result={}
    for field in ('goods_total','payable_total'):
        if field in orders:
            for (source,day), value in orders.groupby(['source','_date'])[field].sum(min_count=1).items():
                result[(source,day,field)]=float(value)
    lines=tables.get('lines',pd.DataFrame())
    if 'line_amount' in lines:
        joined=lines[['order_id','line_amount']].merge(orders[['order_id','source','_date']],on='order_id',how='left',validate='many_to_one')
        for (source,day), value in joined.groupby(['source','_date']).line_amount.sum(min_count=1).items():
            result[(source,day,'line_amount')]=float(value)
    return result


def compare(refs, values):
    compared=mismatch=0; examples=[]
    for ref in refs:
        day=str(ref['date'])[:10];actual=values.get((ref['source'],day,ref['field']))
        if actual is None or not np.isfinite(actual):continue
        compared+=1
        if not np.isclose(actual,ref['value'],rtol=1e-5,atol=1):
            mismatch+=1
            if len(examples)<5: examples.append(dict(**ref,actual=actual))
    return dict(references=len(refs),compared=compared,mismatch=mismatch,
                mismatch_rate=mismatch/compared if compared else None,examples=examples)


def main():
    baseline=json.loads((OUT/'before.json').read_text())
    priority=Counter()
    for line in (ROOT/'artifacts/runs/public_r1_t11/pred.jsonl').open():
        r=json.loads(line)
        if r['prediction']['type']!='abstain' and r.get('features',{}).get('vote_share')==1:priority[r['business_id']]+=1
    report=json.loads((OUT/'rebuild.json').read_text()) if (OUT/'rebuild.json').exists() else []
    completed={r['shop'] for r in report}
    for row in sorted(baseline,key=lambda r:(-priority[r['shop']],r['shop'])):
        shop=row['shop']; raw_rows=row['coverage']['raw_rows']
        if shop in completed:continue
        if raw_rows>300000:
            report.append(dict(shop=shop,status='cloud_required',raw_rows=raw_rows));continue
        print('BUILD',shop,raw_rows,flush=True)
        dest=ROOT/'artifacts/canon'/shop
        old,_=load_tables(dest);before=daily(old);del old;gc.collect()
        inv=json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
        profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        tables,diagnostics=build_shop(profile,DATA_ROOT/inv['split']/'data'/shop,dest)
        refs=diagnostics.get('embedded_totals',[])
        report.append(dict(shop=shop,status='rebuilt',raw_rows=raw_rows,priority_unanimous=priority[shop],
            derivations=diagnostics.get('derivations',{}),repaired_detail_headers=diagnostics.get('repaired_detail_headers',0),
            exclusions=[m for m in diagnostics['parse'] if 'excluded_export_rows' in m],warnings=diagnostics['warnings'],
            embedded_before=compare(refs,before),embedded_after=compare(refs,daily(tables))))
        (OUT/'rebuild.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')
        del tables,diagnostics,profile;gc.collect()
    (OUT/'rebuild.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')


if __name__=='__main__':main()
