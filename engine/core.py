"""Small, deterministic canonical views. No raw files or shop-specific rules."""
from __future__ import annotations
import json
from datetime import date, datetime
from pathlib import Path
import pandas as pd
from .errors import Unanswerable
from .period import Period


def identity(text):
    # Keep Vietnamese letters and every digit; punctuation/spacing/case carry no identity.
    return ''.join(c for c in str(text or '').casefold() if c.isalnum())


def day(value):
    if value is None: return None
    if isinstance(value, datetime): return value.date()
    if isinstance(value, date): return value
    return date.fromisoformat(str(value)[:10])


def records(table):
    if isinstance(table, pd.DataFrame):
        return [{k: None if v is None or pd.api.types.is_scalar(v) and bool(pd.isna(v)) else v
                 for k, v in row.items()} for row in table.to_dict('records')]
    return [r.model_dump() if hasattr(r, 'model_dump') else dict(r) for r in table]


class Shop:
    def __init__(self, tables, as_of=None, *, data_start=None, data_end=None, metadata=None):
        self.tables = {k: records(v) for k, v in tables.items()}
        self.metadata = metadata or {}
        dates = []
        for rows in self.tables.values():
            for r in rows:
                for k in ('order_date', 'date', 'pay_date', 'as_of', 'ts', 'received_date', 'delivery_date'):
                    if r.get(k) is not None: dates.append(day(r[k]))
        self.data_start = day(data_start) or (min(dates) if dates else None)
        self.data_end = day(data_end) or (max(dates) if dates else None)
        self.as_of = day(as_of) or self.data_end
        if self.as_of is None: raise Unanswerable('Không có ngày dữ liệu')
        self.has_customer_codes = any(r.get('customer_id') for t in ('orders', 'customers') for r in self.tables.get(t, []))
        self.products = {str(r.get('product_id') or r.get('name')): r for r in self.tables.get('products', [])}
        self._products_by_name = {}
        for product in self.products.values():
            self._products_by_name.setdefault(product.get('name'), product)
        self.order_map = {r['order_id']: r for r in self.tables.get('orders', [])}

    @classmethod
    def load(cls, canon_dir, as_of=None):
        folder = Path(canon_dir)
        manifest = json.loads((folder/'manifest.json').read_text())
        tables = {}
        for role, filename in manifest['tables'].items():
            path = folder/filename
            if folder.resolve() not in path.resolve().parents: raise ValueError('Table path escapes canonical directory')
            if path.suffix == '.parquet': table = pd.read_parquet(path)
            elif path.suffix == '.pkl': table = pd.read_pickle(path)
            else: raise ValueError(f'Unsupported canonical format: {path.suffix}')
            for c in manifest.get('json_columns', {}).get(role, []):
                table[c] = table[c].map(lambda v: json.loads(v) if isinstance(v, str) else v)
            tables[role] = table
        shop = cls(tables, as_of, metadata=manifest)
        # Pay join/conversion cost once on load, before serving repeated queries.
        from .vector import frame
        if 'orders' in shop.tables:
            try:
                frame(shop, 'orders')
                if 'lines' in shop.tables: frame(shop, 'lines')
            except Unanswerable:
                pass  # Missing capabilities remain typed query failures.
        return shop

    def require(self, table, *fields):
        if table not in self.tables: raise Unanswerable(f'Thiếu bảng {table}')
        rows = self.tables[table]
        for field in fields:
            if rows and any(r.get(field) is None for r in rows):
                raise Unanswerable(f'Thiếu {table}.{field}')
        return rows

    def customer_key(self, order):
        if order.get('is_walkin'): return None
        if self.has_customer_codes: return order.get('customer_id') or None
        name = identity(order.get('customer_name'))
        if not name or name in ('khachle', 'khachvanglai', 'kháchlẻ', 'kháchvãnglai', 'walkin'): return None
        return name + '|' + identity(order.get('customer_phone'))

    def product(self, key):
        if str(key) in self.products: return self.products[str(key)]
        return self._products_by_name.get(key, {})

    def factor(self, product, unit):
        p = self.product(product)
        if unit is not None and unit == p.get('base_unit'): return 1
        for r in self.tables.get('unit_conversions', []):
            if r.get('product') in (product, p.get('name')) and r.get('unit') == unit:
                if r.get('factor_to_base') is not None: return r['factor_to_base']
        raise Unanswerable('Thiếu hệ số quy đổi đơn vị')

    def all_orders(self, period):
        rows = self.require('orders', 'order_date')
        result = []
        for r in rows:
            d = day(r['order_date'])
            ts = r.get('order_ts')
            hour = datetime.fromisoformat(str(ts)).hour if ts else None
            if period.hours and ts is None and period.start <= d <= min(period.end, self.as_of):
                raise Unanswerable('Thiếu giờ tạo đơn')
            if d <= self.as_of and period.contains(d, hour):
                if r.get('status') is None: raise Unanswerable('Thiếu orders.status')
                r = dict(r, customer=self.customer_key(r))
                if r['customer'] is None: r['customer_group'] = None
                result.append(r)
        return result

    def eligible_orders(self, period):
        return [r for r in self.all_orders(period) if r['status'] not in ('cancelled', 'returned')]

    def lines(self, period, *, all_status=False):
        orders = {r['order_id']: r for r in (self.all_orders(period) if all_status else self.eligible_orders(period))}
        rows = self.require('lines')
        result = []
        for line in rows:
            if line.get('order_id') not in orders: continue
            p = self.product(line.get('product_id') or line.get('product_name'))
            r = {**p, **orders[line['order_id']], **line}
            r['product'] = line.get('product_id') or line.get('product_name')
            r['product_name'] = line.get('product_name') or p.get('name')
            r['is_goods'] = not bool(line.get('is_non_goods'))
            if r.get('qty_base') is None and r.get('qty') is not None:
                try:
                    r['qty_base'] = r['qty'] * self.factor(r['product'], r.get('unit'))
                except Unanswerable:
                    r['qty_base'] = None  # Revenue does not require quantity conversion.
            result.append(r)
        return result

    def dated(self, table, field, period):
        return [dict(r) for r in self.require(table, field)
                if day(r[field]) <= self.as_of and period.contains(day(r[field]))]

    def history(self, end=None):
        return Period(self.data_start or self.as_of, min(day(end) or self.as_of, self.as_of))
