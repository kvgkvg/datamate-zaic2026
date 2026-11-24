"""Cached pandas views and reductions for the high-volume sales path.

Canonical tables are immutable for a Shop's lifetime; as_of remains query-specific.
Unusual measures retain the reference implementation in measures.py.
"""
import pandas as pd
from .errors import Unanswerable


def time_dimensions(row):
    from .core import day
    from datetime import datetime, timedelta
    d = day(row.get('order_date'))
    if d is not None:
        row.update(day=d, month=d.replace(day=1), week=d-timedelta(days=d.weekday()))
    if row.get('order_ts') is not None: row['hour'] = datetime.fromisoformat(str(row['order_ts'])).hour
    return row

UNSUPPORTED = object()
SUMS = {'revenue': 'line_amount', 'payment_method_revenue': 'line_amount',
        'channel_revenue': 'line_amount', 'customer_group_revenue': 'line_amount',
        'qty_sold_base': 'qty_base', 'cogs': '_cost'}
COUNTS = {'order_count', 'cancelled_order_count', 'returned_order_count', 'distinct_customers'}


def frame(shop, source):
    cache = shop.__dict__.setdefault('_vector_frames', {})
    if source not in cache:
        orders = []
        for raw in shop.require('orders', 'order_date'):
            r = time_dimensions(dict(raw, customer=shop.customer_key(raw)))
            if r['customer'] is None: r['customer_group'] = None
            orders.append(r)
        rows = orders
        if source == 'lines':
            order_map = {r['order_id']: r for r in orders}
            rows = []
            for line in shop.require('lines'):
                if line.get('order_id') not in order_map: continue
                product = line.get('product_id') or line.get('product_name')
                p = shop.product(product)
                r = {**p, **order_map[line['order_id']], **{k:v for k,v in line.items() if v is not None}}
                for field in ('convention_grain','convention_multi'):
                    if order_map[line['order_id']].get(field) or line.get(field):
                        r[field] = {**(order_map[line['order_id']].get(field) or {}), **(line.get(field) or {})}
                # Header status/date/time apply to the entire order. A completed
                # line cannot turn a partially returned order back into a sale.
                for field in ('status', 'order_date', 'order_ts'):
                    r[field] = order_map[line['order_id']].get(field)
                r.update(product=product, product_name=line.get('product_name') or p.get('name'),
                         is_goods=not bool(line.get('is_non_goods')))
                if r.get('qty_base') is None and r.get('qty') is not None:
                    try:
                        r['qty_base'] = r['qty'] * shop.factor(product, r.get('unit'))
                        r['derivations'] = [*r.get('derivations', []), 'qty_base=qty*factor_to_base']
                    except Unanswerable: r['qty_base'] = None
                rows.append(r)
        df = pd.DataFrame(rows)
        if len(df):
            df['_day'] = pd.to_datetime(df['order_date'].astype(str).str[:10])
            df['_weekday'] = df['_day'].dt.day_of_week
            df['_hour'] = pd.to_datetime(df.get('order_ts', pd.Series(None, index=df.index)), errors='coerce', format='mixed').dt.hour
        cache[source] = df
    return cache[source]


def filtered(df, filters):
    for f in filters:
        f = f.model_dump() if hasattr(f, 'model_dump') else f
        dim, op = f['dim'], f.get('op', 'eq')
        value = f.get('values') if f.get('values') is not None else f.get('value')
        from .filtering import filter_value
        from canon.schema import DATES, NUMBERS
        value = filter_value(dim, value)
        if df.empty: return df
        if dim not in df: raise Unanswerable(f'Thiếu chiều {dim}')
        col = df[dim]
        if dim in DATES or dim in ('day','month','week'):
            col = pd.to_datetime(col, errors='coerce')
            value = [pd.Timestamp(v) for v in value] if isinstance(value,list) else pd.Timestamp(value)
        elif dim in NUMBERS or dim in ('hour','weekday'):
            col = pd.to_numeric(col, errors='coerce')
        if op in ('in', 'not_in'):
            mask = col.isin(value)
            if op == 'not_in': mask = ~mask
        elif op == 'contains': mask = col.fillna('').map(lambda x: value in x)
        else:
            try:
                mask = getattr(col, {'eq':'eq','ne':'ne','gt':'gt','ge':'ge','lt':'lt','le':'le'}[op])(value) & col.notna()
            except TypeError:
                from .errors import Abstain
                raise Abstain('Kiểu dữ liệu không phù hợp phép so sánh', 'invalid_spec')
        df = df.loc[mask]
    return df


def window(shop, source, period, all_status=False):
    cache = shop.__dict__.setdefault('_vector_windows', {})
    key = (source, period, shop.as_of, all_status)
    if key in cache: return cache[key]
    df = frame(shop, source)
    if df.empty: return df
    mask = df['_day'].between(pd.Timestamp(period.start), pd.Timestamp(min(period.end, shop.as_of)))
    if period.hours:
        if df.loc[mask, '_hour'].isna().any(): raise Unanswerable('Thiếu giờ tạo đơn')
        mask &= df['_hour'].between(*period.hours)
    if period.weekday is not None: mask &= df['_weekday'].eq(period.weekday)
    if 'status' not in df or df.loc[mask, 'status'].isna().any(): raise Unanswerable('Thiếu orders.status')
    if not all_status: mask &= ~df['status'].isin(['cancelled', 'returned'])
    result = df.loc[mask]
    if len(cache) >= 4: cache.clear()
    cache[key] = result
    return result


def source_rows(name, shop, period, filters=(), **params):
    source = 'lines' if name in SUMS else 'orders'
    all_status = name in ('cancelled_order_count', 'returned_order_count')
    if source == 'lines': window(shop, 'orders', period, all_status)
    rows = window(shop, source, period, all_status)
    if source == 'orders':
        dims = {'product','product_id','product_name','category','base_unit','size','brand','active_ingredient','is_rx'}
        lf = [f for f in filters if (f.dim if hasattr(f, 'dim') else f['dim']) in dims]
        filters = [f for f in filters if f not in lf]
        if lf:
            lines = filtered(window(shop, 'lines', period, all_status), lf)
            if not lines.empty: lines = lines.loc[lines['is_goods']]
            rows = rows.loc[rows['order_id'].isin(lines['order_id'])] if not rows.empty else rows
    elif name in ('qty_sold_base', 'cogs') and not rows.empty:
        rows = rows.loc[rows['is_goods']]
        if name == 'qty_sold_base' and params.get('unit') is not None:
            if 'base_unit' not in rows or rows['base_unit'].isna().any(): raise Unanswerable('Thiếu base_unit')
            rows = rows.loc[rows['base_unit'].eq(params['unit'])]
    return filtered(rows, filters)


def reduce(name, rows, group_by=()):
    if rows.empty: return {} if group_by else 0
    if name in SUMS:
        field = SUMS[name]
        if name == 'cogs':
            for col in ('qty', 'cost_per_unit'):
                if col not in rows or rows[col].isna().any(): raise Unanswerable(f'Thiếu {col}')
            rows = rows.assign(_cost=rows['qty'] * rows['cost_per_unit'])
        if field not in rows or rows[field].isna().any(): raise Unanswerable(f'Thiếu {field}')
        result = rows.groupby(list(group_by), sort=False, dropna=True)[field].sum() if group_by else rows[field].sum()
    else:
        all_groups = rows.groupby(list(group_by), sort=False).size().index if group_by else None
        if name in ('cancelled_order_count','returned_order_count'):
            rows = rows.loc[rows['status'].eq('cancelled' if name.startswith('cancelled') else 'returned')]
        if name == 'distinct_customers':
            result = rows.groupby(list(group_by), sort=False)['customer'].nunique() if group_by else rows['customer'].nunique()
        else:
            result = rows.groupby(list(group_by), sort=False).size() if group_by else len(rows)
    if group_by:
        if name in ('cancelled_order_count','returned_order_count'): result = result.reindex(all_groups, fill_value=0)
        return {(k if isinstance(k, tuple) else (k,)): v.item() if hasattr(v,'item') else v for k,v in result.items()}
    return result.item() if hasattr(result, 'item') else result


def fast(name, shop, period, filters=(), group_by=(), **params):
    if name not in SUMS and name not in COUNTS: return UNSUPPORTED
    rows = source_rows(name, shop, period, filters, **params)
    item_dims = {'product','product_id','product_name','category','base_unit','size','brand','active_ingredient','is_rx'}
    item_selection = bool(item_dims & set(group_by)) or any((f.dim if hasattr(f,'dim') else f['dim']) in item_dims for f in filters)
    if item_selection and not rows.empty and 'row_kind' in rows:
        rows = rows.loc[rows['row_kind'].isna() | rows['row_kind'].isin(['goods','return'])]
    if name in SUMS and not rows.empty and 'convention_grain' in rows:
        from .conventions import rows_once, revenue_rows
        raw = rows.to_dict('records')
        if SUMS[name] == 'line_amount':
            raw = revenue_rows(raw,item_selection=item_selection)
        # Reduce repeated fields within each requested group. Product attribution
        # of invoice money was rejected above; customer/time groups retain keys.
        if group_by:
            groups = {}
            for r in raw: groups.setdefault(tuple(r.get(k) for k in group_by),[]).append(r)
            raw = [r for group in groups.values() for r in rows_once(group,SUMS[name])]
        else: raw = rows_once(raw,SUMS[name])
        rows = pd.DataFrame(raw)
    if any(dim not in rows for dim in group_by): return UNSUPPORTED
    if group_by and any(dim in ('product','product_id','product_name') for dim in group_by) and not rows.empty:
        if 'is_goods' in rows and not rows['is_goods'].all():
            # Product groups originate from goods, while their revenue can include
            # service lines sharing that same product key (the reference semantics).
            keys = rows.loc[rows['is_goods'],list(group_by)].dropna().drop_duplicates()
            rows = rows.merge(keys,on=list(group_by),how='inner',validate='many_to_one')
    return reduce(name, rows, group_by)
