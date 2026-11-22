"""Screen model entity mentions using language rules, never reference answers."""
from collections import Counter
import re
from .normalize import fold, normalize
from .temporal import tag

ALIASES = {'product_id':'product', 'product_name':'product',
           'category_name':'category', 'customer_id':'customer', 'customer_name':'customer',
           'staff':'staff_id', 'staff_name':'staff_id', 'ingredient':'active_ingredient'}
ENTITY_DIMS = {'product', 'category', 'customer', 'staff_id', 'supplier', 'active_ingredient', 'brand'}
GENERIC = {fold(s) for s in ('hàng', 'mặt hàng', 'sản phẩm', 'món', 'khách', 'khách hàng',
           'đơn', 'đơn hàng', 'nhân viên', 'thuốc', 'nhóm', 'hàng hóa', 'nhóm hàng',
           'loại hàng', 'nhà cung cấp', 'hoạt chất', 'thương hiệu', 'sản phẩm nào',
           'mặt hàng nào', 'khách nào', 'khách hàng nào', 'nhân viên nào')}


def drop_reason(dim, text, as_of):
    if ALIASES.get(dim, dim) not in ENTITY_DIMS: return 'non_entity_dim'
    plain = ' '.join(re.findall(r'\w+', fold(normalize(text))))
    if not plain or plain in GENERIC: return 'generic_phrase'
    if tag(text, as_of): return 'temporal_phrase'
    if re.fullmatch(r'(?:(?:gia tri|doanh thu|so luong|so don|tong (?:doanh thu|so luong|so don|tien|gia tri)|trung binh|binh quan|ty le|ti le|phan tram)\b).*', plain):
        return 'measure_phrase'
    return None


def screen_entities(spec, as_of):
    counts = Counter(); kept = []
    for mention in spec.entities:
        reason = drop_reason(mention.dim, mention.text, as_of)
        if reason: counts[reason] += 1
        else: kept.append(mention)
    spec.entities = kept
    return dict(counts)
