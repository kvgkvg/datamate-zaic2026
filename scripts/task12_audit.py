"""Label-free, sequential canon consistency and profile coverage audit."""
import argparse
import gc
import json
import re
from pathlib import Path
import pandas as pd
import numpy as np
from scripts.common import ROOT
from scripts.inventory import load_inventory
from canon.builder import load_tables, extra_names
from canon.schema import TABLES

OUT = ROOT / 'artifacts/task12'


def summary_checks(shop, tables):
    """Expose all declared payment-summary candidates, without guessing labels.

    An extra money column tagged payment has no receipt/refund/net subtype in
    the profile. Compare every such field with every recorded method/sign
    aggregate, and label these comparisons as candidates rather than identity.
    """
    payments=tables.get('payments',pd.DataFrame())
    if not {'pay_date','amount','method'} <= set(payments): return []
    payments=payments.copy()
    payments['_date']=pd.to_datetime(payments.pay_date,errors='coerce').dt.strftime('%Y-%m-%d')
    profile=json.loads((ROOT/f'artifacts/profiles/{shop}.json').read_text())
    result=[]
    for table in profile['tables']:
        if table['role'] in ('orders','sales','lines') or table['role'] in TABLES: continue
        frame=tables.get('other:'+table['name'],pd.DataFrame())
        if 'date' not in frame:continue
        mappings=profile['mappings'][table['name']]['columns']
        extras=extra_names(sorted({c for mapping in mappings.values() for c in mapping}))
        candidates={extras[col] if hint['field']=='extra' else hint['field'] for mapping in mappings.values()
                    for col,hint in mapping.items() if hint.get('semantic')=='payment' and hint.get('kind')=='money'}
        dates=pd.to_datetime(frame.date,errors='coerce').dt.strftime('%Y-%m-%d')
        for field in sorted(candidates & set(frame)):
            values=pd.to_numeric(frame[field],errors='coerce')
            observed=values.groupby(dates).sum(min_count=1).dropna()
            for method,part in payments.groupby('method'):
                for sign in ('net','positive','negative'):
                    amounts=pd.to_numeric(part.amount,errors='coerce')
                    if sign=='positive':amounts=amounts.clip(lower=0)
                    if sign=='negative':amounts=-amounts.clip(upper=0)
                    expected=amounts.groupby(part['_date']).sum(min_count=1).reindex(observed.index,fill_value=0)
                    mismatch=~np.isclose(observed,expected,rtol=1e-5,atol=1)
                    result.append(dict(table=table['name'],field=field,method=method,sign=sign,
                        compared=len(observed),mismatch=int(mismatch.sum()),
                        interpretation='untyped payment-summary candidate; equivalence not asserted'))
    return result


def consistency(tables):
    orders, lines = tables.get('orders', pd.DataFrame()), tables.get('lines', pd.DataFrame())
    result = dict(orders=len(orders), lines=len(lines))
    if 'order_id' not in lines or 'order_id' not in orders: return result
    result['orphan_lines'] = int((~lines.order_id.isin(orders.order_id)).sum())
    result['duplicate_orders'] = int(orders.order_id.duplicated().sum())
    if 'line_amount' not in lines: return result
    amounts = pd.to_numeric(lines.line_amount, errors='coerce')
    counts = lines.groupby('order_id').size()
    complete = amounts.notna().groupby(lines.order_id).sum().eq(counts)
    sums = amounts.groupby(lines.order_id).sum(min_count=1)
    for field in ('goods_total', 'payable_total'):
        if field not in orders: continue
        expected = pd.to_numeric(orders.set_index('order_id')[field], errors='coerce')
        if field == 'payable_total':
            for col, sign in [('order_discount', 1), ('shipping_fee', -1)]:
                if col in orders: expected = expected + sign * pd.to_numeric(orders.set_index('order_id')[col], errors='coerce').fillna(0)
        actual = sums.reindex(expected.index)
        valid = expected.notna() & actual.notna() & complete.reindex(expected.index, fill_value=False)
        mismatch = valid & ~np.isclose(actual, expected, rtol=1e-5, atol=1)
        result[field] = dict(compared=int(valid.sum()), mismatch=int(mismatch.sum()),
                             mismatch_rate=float(mismatch.sum()/valid.sum()) if valid.any() else None,
                             excluded_incomplete=int((expected.notna() & ~valid).sum()))
    return result


def coverage(shop, tables):
    inv = load_inventory(ROOT/f'artifacts/inventory/{shop}.json')
    profile = json.loads((ROOT/f'artifacts/profiles/{shop}.json').read_text())
    missing = {}
    for role, fields in {'lines':['line_amount','qty_base','unit_price','qty'], 'orders':['order_ts','staff_id','goods_total','payable_total'], 'products':['category']}.items():
        frame = tables.get(role, pd.DataFrame())
        missing[role] = [f for f in fields if f not in frame or not frame[f].notna().any()]
    hints = []
    for table in profile['tables']:
        mappings = profile.get('mappings',{}).get(table['name'],{}).get('columns',{})
        for source in table['sources']:
            raw = next((s for s in inv['sources'] if s['name']==source['name']), None)
            if raw is None: continue
            for col, stats in raw['column_stats'].items():
                mapping = mappings.get(source['name'],{}).get(col,{})
                values = [str(v) for v in stats.get('examples',[])]
                kind = stats['guessed_kind']
                time = any(re.search(r'\d[ T]\d{1,2}:\d{2}|^\d{1,2}:\d{2}',v) for v in values)
                if (mapping.get('field','extra') == 'extra' and (kind in ('date','money','code') or time)) or (time and mapping.get('field')=='order_date' and 'order_ts' in missing['orders']):
                    hints.append(dict(table=table['name'],source=source['name'],column=col,kind='time' if time else kind,
                                      mapped=mapping.get('field','extra'),examples=values[:3]))
    return dict(raw_rows=sum(s['n_rows'] for s in inv['sources']),missing=missing,profile_hints=hints,
                gpu_reprofile=bool(hints), summary_sources=[s['name'] for s in inv['sources'] if s['name'] not in {x['name'] for t in profile['tables'] for x in t['sources']}])


def audit(phase):
    path=OUT/f'{phase}.json'
    if phase=='before' and path.exists(): raise ValueError('Baseline exists')
    results=[]
    for folder in sorted((ROOT/'artifacts/canon').iterdir()):
        if not (folder/'manifest.json').exists(): continue
        tables, diagnostics = load_tables(folder)
        provenance=dict(diagnostics.get('derivations',{}))
        orders=tables.get('orders',pd.DataFrame())
        provenance['order_ts_rule']='recorded order_ts; otherwise explicit clock in a mapped order_date column; date-only cells stay missing'
        provenance['order_ts_available']=int(orders.order_ts.notna().sum()) if 'order_ts' in orders else 0
        provenance['order_ts_missing']=len(orders)-provenance['order_ts_available']
        row=dict(shop=folder.name,consistency=consistency(tables),coverage=coverage(folder.name,tables),
                 derivations=provenance, embedded_totals=diagnostics.get('embedded_totals',[]),
                 summary_candidates=summary_checks(folder.name,tables))
        results.append(row)
        print(folder.name,row['consistency'],flush=True)
        del tables, orders; gc.collect()
    path.write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['before','after'])
    OUT.mkdir(parents=True,exist_ok=True);audit(parser.parse_args().phase)
