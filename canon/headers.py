"""Recover sale dates explicitly preserved in canonical extension columns."""
from collections import defaultdict
from datetime import date, datetime
import re

# Only sale/order contexts use these aliases. Never substitute a delivery or
# payment date for the date of an order.
SALE_DATE_FIELDS = ('order_date', 'order_ts', 'x_order_date', 'x_orderdate',
                    'x_ngay', 'x_date', 'x_ngay_ban', 'x_ngayban',
                    'x_ngay_dat', 'x_ngaydat', 'x_ngay_tao', 'x_ngaytao')


def recorded_day(row):
    days = set()
    for field in SALE_DATE_FIELDS:
        value = row.get(field)
        if value is None or str(value) in ('NaT', 'nan', '<NA>'): continue
        if isinstance(value, datetime): days.add(value.date())
        elif isinstance(value, date): days.add(value)
        elif re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:[ T].*)?', str(value)):
            try: days.add(datetime.fromisoformat(str(value)).date())
            except ValueError: pass
    return days


def restore_order_dates(tables):
    dates = defaultdict(set)
    for role in ('orders', 'lines'):
        for row in tables.get(role, []):
            if row.get('order_id') is not None:
                dates[row['order_id']].update(recorded_day(row))
    for row in tables.get('orders', []):
        candidates = dates[row['order_id']]
        if row.get('order_date') is None and len(candidates) == 1:
            row['order_date'] = next(iter(candidates))
