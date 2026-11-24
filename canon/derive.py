"""Measured canonical amount derivation, before persistence and at load."""
import pandas as pd


def derive_line_amounts(lines, orders):
    """Preserve recorded amounts; arithmetic precedes a single-line order total.

    Merchandise subtotal is preferred; payable total is a last resort only for
    a single-line order. Multi-line totals are never allocated to individual items.
    """
    if 'line_amount' not in lines: lines['line_amount'] = float('nan')
    provenance = {}
    def fill(values, rule):
        mask = lines.line_amount.isna() & values.notna()
        lines.loc[mask,'line_amount'] = values[mask]
        provenance[rule] = int(mask.sum())
    if {'qty','unit_price'} <= set(lines):
        safe = lines.apply(lambda r: all((r.get('convention_grain') or {}).get(f,{}).get('grain','line') == 'line'
                          for f in ('qty','unit_price','line_discount')),axis=1) if 'convention_grain' in lines else pd.Series(True,index=lines.index)
        fill((lines.qty * lines.unit_price - lines.get('line_discount', pd.Series(0,index=lines.index)).fillna(0)).where(safe),
             'line_amount=qty*unit_price-line_discount')
    counts = lines.groupby('order_id').size()
    if 'order_id' in orders:
        for field in ('goods_total','payable_total'):
            if field in orders:
                values = lines.order_id.map(orders.set_index('order_id')[field])
                fill(values.where(lines.order_id.map(counts).eq(1)),f'line_amount=single_order.{field}')
    provenance['line_amount_missing'] = int(lines.line_amount.isna().sum())
    return provenance


def repair_detail_headers(profile, tables):
    import numpy as np
    orders, lines = tables.get('orders'), tables.get('lines')
    if orders is None or lines is None or not {'qty','unit_price','line_amount'} <= set(lines): return 0
    changed = 0
    for table in profile.tables:
        if table.role != 'orders': continue
        for source in table.sources:
            mapping = profile.mappings[table.name].columns[source.name]
            for column, hint in mapping.items():
                if hint.field not in ('goods_total','payable_total'): continue
                shared = any(t.role in ('sales','lines') and any(s.name==source.name for s in t.sources)
                    and profile.mappings[t.name].columns[source.name].get(column) is not None
                    and profile.mappings[t.name].columns[source.name][column].field=='line_amount' for t in profile.tables)
                if not shared: continue
                part = lines.loc[lines['_source'].eq(source.name)]
                expected = part.qty * part.unit_price - part.get('line_discount',pd.Series(0,index=part.index)).fillna(0)
                valid = expected.notna() & part.line_amount.notna()
                if not valid.any() or np.isclose(expected[valid],part.loc[valid,'line_amount'],rtol=1e-5,atol=1).mean()<.95: continue
                amounts = part.line_amount.groupby(part.order_id).sum(min_count=1)
                mask = orders['_source'].eq(source.name) & orders.order_id.isin(amounts.index)
                orders.loc[mask,hint.field] = orders.loc[mask,'order_id'].map(amounts)
                changed += int(mask.sum())
    return changed
