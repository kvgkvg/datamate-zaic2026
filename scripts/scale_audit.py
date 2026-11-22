#!/usr/bin/env python3
"""Sequential, input-only canonical scale/cardinality audit (no questions or labels)."""
import argparse
import gc
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from canon.builder import load_tables
from canon.schema import MONEY


def audit(folder):
    tables, diagnostics = load_tables(folder)
    lines = tables.get('lines', pd.DataFrame(columns=['order_id']))
    orders = tables.get('orders', pd.DataFrame(columns=['order_id']))
    # Engine uses dictionary lookups: one header/product per key, no payment
    # join on the sales path. Measure equivalent left joins with validation.
    joins = []
    for role, key, source in [('orders', 'order_id', lines), ('products', 'product_id', lines),
                               ('customers', 'customer_id', orders)]:
        right = tables.get(role)
        if right is None or key not in source or key not in right: continue
        unique = right[[key]].drop_duplicates()
        after = len(source[[key]].merge(unique, on=key, how='left', validate='many_to_one'))
        joins.append(dict(join=f'{"orders" if role == "customers" else "lines"}->{role}', before=len(source), after=after,
                          duplicate_keys=int(right[key].duplicated().sum()),
                          matched_rows=int(source[key].isin(unique[key]).sum())))
    if 'payments' in tables:
        payments = tables['payments']
        grouped = payments.groupby('order_id', dropna=False).size()
        safe = payments.groupby('order_id',as_index=False,dropna=False).size()
        assert len(lines[['order_id']].merge(safe,on='order_id',how='left',validate='many_to_one')) == len(lines)
        joins.append(dict(join='lines->payments (not joined; per-order lookup)', before=len(lines), after=len(lines),
                          unsafe_raw_join_rows=int(lines.order_id.map(grouped).fillna(1).clip(lower=1).sum())))
    money = {f'{role}.{c}': pd.to_numeric(df[c], errors='coerce').dropna()
             for role, df in tables.items() for c in df if c in MONEY}
    fractional = {k:float((v.sub(v.round()).abs()>1e-7).mean()) for k,v in money.items() if len(v)}
    agree = None
    scale_mismatch = 0
    if {'qty','unit_price','line_amount'} <= set(lines):
        expected = lines.qty * lines.unit_price - lines.get('line_discount', pd.Series(0,index=lines.index)).fillna(0)
        valid = expected.notna() & lines.line_amount.notna()
        ratios = lines.loc[valid,'line_amount'].astype(float).div(expected[valid].astype(float).replace(0,float('nan')))
        scale_mismatch = int(((ratios>5)|(ratios.between(.00001,.2))).sum())
        agree = float(np.isclose(lines.loc[valid,'line_amount'].astype(float),expected[valid].astype(float), rtol=1e-5,atol=1).mean()) if valid.any() else None
    constant = repeated_total = 0
    revenue = pd.Series(dtype=float)
    multi = 0
    if 'line_amount' in lines:
        groups = lines.groupby('order_id').line_amount
        counts, unique, amounts = groups.size(), groups.nunique(), groups.first()
        multi = int(counts.gt(1).sum()); mask = counts.gt(1) & unique.eq(1)
        constant = int(mask.sum())
        for field in ('goods_total','payable_total'):
            if field in orders:
                totals = orders.drop_duplicates('order_id').set_index('order_id')[field].reindex(amounts.index)
                repeated_total += int((mask & pd.Series(np.isclose(amounts.astype(float),totals.astype(float),equal_nan=False),index=amounts.index)).sum())
        revenue = groups.sum(min_count=1)
    flags = []
    if any(j['after']>j['before'] for j in joins): flags.append('JOIN_MULTIPLICATION')
    if orders.order_id.duplicated().any(): flags.append('DUPLICATE_HEADERS')
    if repeated_total: flags.append('REPEATED_ORDER_TOTAL_CANDIDATE')
    if scale_mismatch: flags.append('SCALE_ARITHMETIC')
    if agree is not None and agree < .95: flags.append('LINE_ARITHMETIC')
    if any(v>.05 for v in fractional.values()): flags.append('FRACTIONAL_MONEY')
    med = {k:float(v.abs().median()) for k,v in money.items() if k in ('lines.unit_price','lines.line_amount') and len(v)}
    if med.get('lines.unit_price',1e9)<1000: flags.append('LOW_MONEY_MAGNITUDE')
    return dict(shop=folder.name,lines=len(lines),orders=len(orders),joins=joins,arithmetic_share=agree,
                scale_mismatch_lines=scale_mismatch, multi_line_orders=multi,constant_line_amount_orders=constant,repeated_order_total_candidates=repeated_total,
                medians=med,fractional_money_share=fractional,revenue_per_order={str(k):None if pd.isna(v) else float(v) for k,v in revenue.quantile([0,.5,.9,.99,1]).items()},
                flags=flags,build_warnings=diagnostics.get('warnings',[]))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--canon-dir',type=Path,default=Path('artifacts/canon'));p.add_argument('--out',type=Path,required=True)
    args=p.parse_args(); results=[]
    print('| Shop | Lines | Orders | Arithmetic | Constant/multi | Median price | Median amount | Max fractional | Revenue p50/p99 | Flags |',flush=True)
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---|',flush=True)
    for folder in sorted(args.canon_dir.iterdir()):
        if not (folder/'manifest.json').exists():continue
        row=audit(folder); results.append(row)
        print(f"| {row['shop']} | {row['lines']} | {row['orders']} | {row['arithmetic_share']} | {row['constant_line_amount_orders']}/{row['multi_line_orders']} | {row['medians'].get('lines.unit_price')} | {row['medians'].get('lines.line_amount')} | {max(row['fractional_money_share'].values(),default=0):.3f} | {row['revenue_per_order'].get('0.5')}/{row['revenue_per_order'].get('0.99')} | {', '.join(row['flags'])} |",flush=True)
        gc.collect()
    print('\n| Shop | Join | Before | After | Duplicate keys | Unsafe raw payment join |')
    print('|---|---|---:|---:|---:|---:|')
    for row in results:
        for join in row['joins']:
            print(f"| {row['shop']} | {join['join']} | {join['before']} | {join['after']} | {join.get('duplicate_keys',0)} | {join.get('unsafe_raw_join_rows','')} |")
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
