"""Promote explicit product attributes from supplementary catalogues."""
from collections import defaultdict
import re
import unicodedata


def key(value):
    text = str(value or '').casefold().replace('đ', 'd')
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', text)
                                           if not unicodedata.combining(c)))


GROUP_COLUMNS = {'category', 'group', 'productgroup', 'druggroup', 'nhomhang',
                 'nhomhanghoa', 'nhomthuoc', 'nhomduoc', 'nhomduocly'}
ATTRIBUTES = ('name', 'base_unit', 'category', 'active_ingredient', 'is_rx', 'brand', 'size')


def enrich_products(tables):
    """Require a product key, reject conflicting attributes, preserve master values."""
    products = [dict(r) for r in tables.get('products', [])]
    by_id = {str(r['product_id']):r for r in products if r.get('product_id') is not None}
    attributes = defaultdict(lambda: defaultdict(set))
    for role, rows in tables.items():
        if role != 'products' and not role.startswith(('other:', 'other_')): continue
        # No customer/order/transaction table can masquerade as a catalogue.
        if any('order_id' in r or 'receipt_id' in r for r in rows): continue
        for row in rows:
            code = row.get('product_id')
            if code is None: continue
            for field, value in row.items():
                normalized = key(field.removeprefix('x_'))
                target = 'category' if normalized in GROUP_COLUMNS else field
                if target in ATTRIBUTES and value is not None and isinstance(value, (str, bool, int, float)):
                    attributes[str(code)][target].add(value)
    for code, fields in attributes.items():
        product = by_id.get(code)
        if product is None:
            product = dict(product_id=code); products.append(product); by_id[code] = product
        for field, values in fields.items():
            if product.get(field) is None and len(values) == 1: product[field] = next(iter(values))
    return products
