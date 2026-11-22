"""Rulebook comparison windows; no question text, labels, or shop identity."""
from dataclasses import replace
from datetime import timedelta
from .core import day
from .period import Period, resolve, previous, shift_month
from .errors import Abstain, Unanswerable


def price_event(shop, period, filters, new_price=None):
    from .measures import select
    rows = select(shop.dated('price_history', 'effective_date', shop.history()), filters)
    events, seen, last = [], set(), {}
    for row in sorted(rows, key=lambda r: day(r['effective_date'])):
        key = row.get('product')
        price = row.get('new_price')
        old = row.get('old_price')
        if old is None: old = last.get(key)
        if key is None or price is None: raise Unanswerable('Thiếu mặt hàng hoặc giá mới')
        if old is not None and price > old and (key, price) not in seen:
            seen.add((key, price))
            if (new_price is None or price == new_price) and period.contains(day(row['effective_date'])):
                events.append(row)
        last[key] = price
    if len(events) != 1: raise Unanswerable('Cần một lần tăng giá xác định')
    return events[0]


def windows(shop, spec, period, filters, calendar_path=None):
    target = spec.compare_to
    kind = target.kind if target else None
    if target and spec.compare_period:
        raise Abstain('compare_to and compare_period are mutually exclusive', 'invalid_spec')
    if kind == 'price_increase':
        if spec.measure != 'qty_sold_base':
            raise Abstain('Price effect requires base-unit quantity', 'invalid_spec')
        from .query import Filter
        event = price_event(shop, period, filters, target.new_price)
        d, n = day(event['effective_date']), target.n
        period = Period(d, d+timedelta(days=n-1))
        baseline = Period(d-timedelta(days=n), d-timedelta(days=1))
        filters = [*filters, Filter(dim='product', value=event['product'])]
    elif kind == 'same_period_last_year':
        baseline = replace(period, start=shift_month(period.start, -12), end=shift_month(period.end, -12))
    elif kind == 'morning':
        if period.hours != (14, 21): raise Abstain('Morning baseline requires afternoon target', 'invalid_spec')
        baseline = replace(period, hours=(6, 13))
    elif kind == 'before_tet':
        if period.kind != 'tet': raise Abstain('before_tet requires tet target', 'invalid_spec')
        baseline = previous(period)
    elif kind == 'previous' or spec.compare_period is None:
        baseline = previous(period)
    else:
        cp = spec.compare_period
        # Relative previous periods are relative to the target, not as_of.
        # A this_month comparison always uses the rulebook's clipped same days.
        if (cp.kind == 'last_month' and period.kind in ('month', 'this_month', 'last_month')) or (
                period.kind == 'this_month' and cp.kind == 'month' and
                resolve(cp, shop.as_of).start == previous(period).start):
            baseline = previous(period)
        elif cp.kind == 'last_week' and period.kind in ('week', 'this_week', 'last_week'):
            baseline = previous(period)
        else:
            baseline = resolve(cp, shop.as_of, shop.data_start, shop.data_end, calendar_path)
    period.check_coverage(shop.data_start, shop.data_end)
    baseline.check_coverage(shop.data_start, shop.data_end)
    return period, baseline, filters


def derived_dependency(shop, spec):
    """Conservative dependency feature, not proof every selected row was derived."""
    from .measures import REGISTRY
    fields = {cap.split('.')[-1] for cap in REGISTRY[spec.measure].required_capabilities}
    fields.update(f.dim for f in spec.filters)
    fields.update(spec.group_by)
    if spec.measure in ('revenue', 'avg_order_value', 'gross_profit', 'net_profit', 'customer_group_share'):
        fields.add('line_amount')
    if spec.measure in ('qty_sold_base', 'most_popular_item', 'price_increase_effect'):
        fields.add('qty_base')
    if spec.period.kind != 'all_data': fields.update(('order_date', 'order_ts'))
    return any(rule.split('=')[0].split('.')[-1] in fields and count
               for rule, count in shop.metadata.get('derivations', {}).items())
