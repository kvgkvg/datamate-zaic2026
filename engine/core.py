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


def restore_sales(tables):
    """Honor explicit return evidence and order-only service ledger amounts."""
    orders = {r['order_id']: r for r in tables.get('orders', [])}
    counts = {}
    groups = {}
    for line in tables.get('lines', []):
        key = line.get('order_id')
        counts[key] = counts.get(key, 0)+1
        groups.setdefault(key, []).append(line)
        order = orders.get(key)
        if order is not None and order.get('status') != 'cancelled' and (
                line.get('status') == 'returned' or (line.get('qty') or 0) < 0 or
                (line.get('returned_qty') or 0) > 0):
            order['status'] = 'returned'
    restored = []
    for key, lines in groups.items():
        order = orders.get(key, {})
        # An order-only export can retain repeated header/footer records as
        # synthetic lines. The recorded order subtotal belongs to one order,
        # never to each repeated header. Real item/service lines keep their
        # amounts and quantities untouched.
        if order.get('goods_total') is not None and all(
                r.get('is_non_goods') and r.get('line_amount') is None and
                r.get('goods_total') is not None and
                all(r.get(k) is None for k in ('product_id','product_name','qty','unit_price'))
                for r in lines):
            restored.append(dict(lines[0],line_amount=order['goods_total']))
        else:
            restored.extend(lines)
    if groups: tables['lines'] = restored
    for line in restored:
        if line.get('line_amount') is None:
            order = orders.get(line.get('order_id'), {})
            if line.get('qty') is not None and line.get('unit_price') is not None and all(
                    (line.get('convention_grain') or {}).get(f,{}).get('grain','line') == 'line'
                    for f in ('qty','unit_price','line_discount')):
                line['line_amount'] = line['qty'] * line['unit_price'] - (line.get('line_discount') or 0)
                line.setdefault('derivations', []).append('line_amount=qty*unit_price-line_discount')
            elif counts[line.get('order_id')] == 1:
                for field in ('goods_total', 'payable_total'):
                    if order.get(field) is not None:
                        line['line_amount'] = order[field]
                        line.setdefault('derivations', []).append('line_amount=single_order.'+field)
                        break
        # Canonical order-only ledgers have one synthetic non-goods line.
        # goods_total is the recorded merchandise subtotal, never payable_total
        # (which can contain order discounts, tax and shipping).
        if (counts[line.get('order_id')] == 1 and line.get('is_non_goods') and
                line.get('line_amount') is None and line.get('goods_total') is not None and
                all(line.get(k) is None for k in ('product_id','product_name','qty','unit_price'))):
            line['line_amount'] = line['goods_total']


class Shop:
    def __init__(self, tables, as_of=None, *, data_start=None, data_end=None, metadata=None):
        self.tables = {k: records(v) for k, v in tables.items()}
        # Legacy snapshots can store canonical dates as strings. Normalize the
        # vocabulary once, before either row or vector execution sees it.
        from canon.schema import DATES, NUMBERS
        from canon.builder import parse_date, number
        for rows in self.tables.values():
            for row in rows:
                for field in DATES & row.keys():
                    value = row[field]
                    if value is not None:
                        parsed = parse_date(value)
                        row[field] = (parsed.to_pydatetime() if field in ('order_ts', 'ts') else parsed.date()) if parsed is not None else None
                for field in NUMBERS & row.keys():
                    if row[field] is not None and isinstance(row[field],str):
                        row[field] = number(row[field])
        # Header lookup is many-to-one even for old canonical snapshots.
        if self.tables.get('orders') and len({r['order_id'] for r in self.tables['orders']}) < len(self.tables['orders']):
            from canon.builder import _order_headers
            headers, _ = _order_headers(pd.DataFrame(self.tables['orders']))
            self.tables['orders'] = records(headers)
        self.metadata = metadata or {}
        from canon.headers import restore_order_dates
        restore_order_dates(self.tables)
        restore_sales(self.tables)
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
        from canon.attributes import enrich_products
        products = enrich_products(self.tables)
        if products: self.tables['products'] = products
        self.products = {str(r.get('product_id') or r.get('name')): r for r in products}
        alias_name_codes = {}
        for product in products:
            if product.get('product_id') is not None and product.get('name') is not None:
                alias_name_codes.setdefault(identity(product['name']),set()).add(product['product_id'])
        # Some exports have only sale lines. Their recorded names/codes still
        # form an entity catalogue; no price/category is inferred from names.
        for r in self.tables.get('lines', []):
            if not r.get('product_id') and r.get('convention_aliases_product_name'):
                codes = alias_name_codes.get(identity(r.get('product_name')),set())
                if len(codes) == 1: r['product_id'] = next(iter(codes))
            key = str(r.get('product_id') or r.get('product_name') or '')
            if not key or r.get('is_non_goods'): continue
            product = self.products.setdefault(key, dict(product_id=r.get('product_id'), name=r.get('product_name')))
            aliases = r.get('convention_aliases_product_name') or r.get('convention_aliases_product_id')
            if aliases:
                product['aliases'] = list(dict.fromkeys([*(product.get('aliases') or []), *aliases]))
            for field in ('name', 'base_unit', 'category', 'brand', 'size', 'active_ingredient'):
                value = r.get('product_name') if field == 'name' else r.get(field)
                if product.get(field) is None and value is not None: product[field] = value
        # Without catalogue codes, spelling variants identify the same recorded
        # name. With codes, duplicate names remain distinct and ambiguous.
        from .query import folded
        name_keys = {}
        for code, product in sorted(self.products.items()):
            if not product.get('product_id'):
                name_keys.setdefault(folded(product.get('name')), code)
        for code, product in list(self.products.items()):
            if not product.get('product_id') and name_keys.get(folded(product.get('name'))) != code:
                del self.products[code]
        for line in self.tables.get('lines', []):
            if not line.get('product_id') and line.get('product_name'):
                code = name_keys.get(folded(line['product_name']))
                if code is not None: line['product_name'] = code
        base_units = {}
        for row in self.tables.get('lines', []):
            key = str(row.get('product_id') or row.get('product_name') or '')
            if row.get('unit') and row.get('qty') and row.get('qty_base') == row.get('qty'):
                base_units.setdefault(key, set()).add(row['unit'])
        for key, units in base_units.items():
            if key in self.products and self.products[key].get('base_unit') is None and len(units) == 1:
                self.products[key]['base_unit'] = next(iter(units))
        self._products_by_name = {}
        for product in self.products.values():
            self._products_by_name.setdefault(identity(product.get('name')), product)
        self._factors = {}
        for row in self.tables.get('unit_conversions', []):
            if row.get('product') is None or row.get('unit') is None: continue
            key = ('*' if row.get('product') == '*' else identity(row.get('product')), identity(row.get('unit')))
            self._factors.setdefault(key, set()).add(row.get('factor_to_base'))
        self.payments_by_order = {}
        for row in self.tables.get('payments', []):
            self.payments_by_order.setdefault(row.get('order_id'), []).append(row)
        self.order_map = {r['order_id']: r for r in self.tables.get('orders', [])}
        from collections import Counter
        derivations = Counter()
        for line in self.tables.get('lines', []):
            if line.get('qty_base') is None and line.get('qty') is not None:
                try:
                    line['qty_base'] = line['qty'] * self.factor(line.get('product_id') or line.get('product_name'), line.get('unit'))
                    line.setdefault('derivations', []).append('qty_base=qty*factor_to_base')
                except Unanswerable: pass
            derivations.update(line.get('derivations', []))
        self.metadata['derivations'] = dict(derivations)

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
        return self._products_by_name.get(identity(key), {})

    def factor(self, product, unit):
        p = self.product(product)
        if unit is None: raise Unanswerable('Thiếu đơn vị bán')
        if identity(unit) == identity(p.get('base_unit')): return 1
        keys = {identity(product), identity(p.get('name')), identity(p.get('product_id'))} - {''}
        values = set().union(*(self._factors.get((key, identity(unit)), set()) for key in keys))
        if not values: values = self._factors.get((identity(p.get('category')), identity(unit)), set())
        if not values: values = self._factors.get(('*', identity(unit)), set())
        if values:
            if len(values) == 1 and next(iter(values)) is not None and next(iter(values)) > 0:
                return next(iter(values))
            raise Unanswerable('Hệ số quy đổi không xác định')
        # Rulebook §10, unless an explicit catalogue unit contradicts it.
        if p.get('base_unit') is not None: raise Unanswerable('Thiếu hệ số quy đổi đơn vị')
        return 1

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
                from .vector import time_dimensions
                r = time_dimensions(dict(r, customer=self.customer_key(r)))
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
            r = {**p, **orders[line['order_id']], **{k:v for k,v in line.items() if v is not None}}
            for field in ('convention_grain','convention_multi'):
                if orders[line['order_id']].get(field) or line.get(field):
                    r[field] = {**(orders[line['order_id']].get(field) or {}), **(line.get(field) or {})}
            for field in ('status', 'order_date', 'order_ts'):
                r[field] = orders[line['order_id']].get(field)
            r['product'] = line.get('product_id') or line.get('product_name')
            r['product_name'] = line.get('product_name') or p.get('name')
            r['is_goods'] = not bool(line.get('is_non_goods'))
            if r.get('qty_base') is None and r.get('qty') is not None:
                try:
                    r['qty_base'] = r['qty'] * self.factor(r['product'], r.get('unit'))
                    r['derivations'] = [*r.get('derivations', []), 'qty_base=qty*factor_to_base']
                except Unanswerable:
                    r['qty_base'] = None  # Revenue does not require quantity conversion.
            result.append(r)
        return result

    def dated(self, table, field, period):
        return [dict(r) for r in self.require(table, field)
                if day(r[field]) <= self.as_of and period.contains(day(r[field]))]

    def history(self, end=None):
        return Period(self.data_start or self.as_of, min(day(end) or self.as_of, self.as_of))
