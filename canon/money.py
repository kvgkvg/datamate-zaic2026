"""Money conventions inferred once per source column, never from answer labels."""
import re
import pandas as pd
from canon.schema import MONEY


def unit_scale(readme):
    text = str(readme).casefold()
    return 1000 if re.search(r'nghìn\s+đồng|ngàn\s+đồng|đơn\s*vị\s*[:：]?\s*(?:nghìn|ngàn)|\bx\s*1000\b', text) else 1


def parse_money_column(values, decimal='auto', scale=1):
    from canon.builder import number
    import math

    def bare(value):
        raw = re.sub(r'\s+', '', str(value).casefold())
        if raw.startswith('(') and raw.endswith(')'): raw = '-' + raw[1:-1]
        raw = re.sub(r'^[₫đ$€£]+', '', raw)
        return re.sub(r'(?:vnđ|vnd|đ|₫|[$€£])$', '', raw)

    text = values.dropna().map(bare)
    numeric = text[text.str.fullmatch(r'[+-]?\d[\d.,]*')]
    separated = numeric[numeric.str.contains(r'[.,]', regex=True)]
    votes = {'.': 0, ',': 0, 'group_dot': 0, 'group_comma': 0}
    for raw in separated:
        if '.' in raw and ',' in raw:
            votes['.' if raw.rfind('.') > raw.rfind(',') else ','] += 1
        elif re.fullmatch(r'[+-]?\d+(?:\.\d{3})+', raw): votes['group_dot'] += 1
        elif re.fullmatch(r'[+-]?\d+(?:,\d{3})+', raw): votes['group_comma'] += 1
        elif '.' in raw: votes['.'] += 1
        elif ',' in raw: votes[','] += 1
    decision = max(votes, key=votes.get)
    # One decision for the whole column, including minority three-digit cells.
    # Plain integers are neutral; ties use the profile or decimal-dot default.
    if not len(separated) or votes[decision] <= len(separated)/2:
        decision = decimal if decimal != 'auto' else '.'
    def parse(value):
        if value is None: return None
        raw = bare(value)
        # Explicit k/tr values carry their own unit, independent of README units.
        if re.search(r'(?:k|tr|triệu|nghìn|ngàn)', raw, re.I): return number(raw)
        # A decimal fraction with 1/2 digits is unambiguous even when most
        # cells in this export use thousands grouping (e.g. 35000.0).
        if re.fullmatch(r'[+-]?\d+[.,]\d{1,2}', raw) or ('.' in raw and ',' in raw):
            return number(raw) * scale if number(raw) is not None else None
        if decision in ('group_dot','group_comma'):
            raw = raw.replace('.' if decision == 'group_dot' else ',', '')
            if decision == 'group_dot': raw = raw.replace(',', '.')
        else:
            raw = raw.replace(',' if decision == '.' else '.', '')
            if decision == ',': raw = raw.replace(',', '.')
        try: parsed = float(raw)
        except ValueError: return None
        return parsed * scale if math.isfinite(parsed) else None
    return values.map(parse), decision


def repair_order_amounts(tables):
    """Remap repeated amounts only with an independent matching order header."""
    import numpy as np
    lines, orders = tables.get('lines'), tables.get('orders')
    if lines is None or orders is None or not {'line_amount','qty','unit_price'} <= set(lines): return 0
    expected = lines.qty * lines.unit_price - lines.get('line_discount', pd.Series(0,index=lines.index)).fillna(0)
    groups = lines.groupby('order_id').line_amount
    counts, unique, amount = groups.size(), groups.nunique(), groups.first()
    candidates = counts.gt(1) & unique.eq(1)
    matches = pd.Series(False,index=amount.index)
    for field in ('goods_total','payable_total'):
        if field in orders:
            totals = orders.set_index('order_id')[field].reindex(amount.index)
            matches |= np.isclose(amount.astype(float),totals.astype(float),rtol=1e-5,atol=1)
    bad = ~pd.Series(np.isclose(lines.line_amount.astype(float),expected.astype(float),rtol=1e-5,atol=1),index=lines.index)
    # Payable totals may include shipping or order discounts, so their sum
    # need not equal the item arithmetic. Never rewrite already agreeing lines.
    sums = expected.groupby(lines.order_id).sum(min_count=1).reindex(amount.index)
    candidates &= matches
    # Infer a mapping error within a source column, not from rare equal-priced
    # items. Some profiles map the very same raw line amount into headers too.
    sources = (lines.groupby('order_id')['_source'].first() if '_source' in lines
               else pd.Series('column',index=amount.index))
    multi = counts.gt(1)
    systematic = candidates[multi].groupby(sources[multi]).mean().ge(.5)
    candidates &= sources.map(systematic).eq(True)
    keys = candidates[candidates].index
    mask = lines.order_id.isin(keys) & bad & expected.notna()
    if 'convention_grain' in lines:
        mask &= ~lines.convention_grain.map(lambda g: isinstance(g,dict) and 'line_amount' in g)
    repaired_keys = lines.loc[mask,'order_id'].unique()
    if len(repaired_keys):
        if 'goods_total' not in orders: orders['goods_total'] = float('nan')
        missing = orders.order_id.isin(repaired_keys) & orders.goods_total.isna()
        orders.loc[missing,'goods_total'] = orders.loc[missing,'order_id'].map(sums)
    lines.loc[mask,'line_amount'] = expected[mask]
    return int(mask.sum())
