"""Conservative repairs backed by explicit source-column semantics."""
from .attributes import key


SALE_FIELDS = {
    'soluong': 'qty', 'soluongsanpham': 'qty', 'quantity': 'qty',
    'soluongquydoi': 'qty_base', 'qtybase': 'qty_base',
    'tenhanghoa': 'product_name', 'tensanpham': 'product_name',
    'dongia': 'unit_price', 'donvitinh': 'unit',
}


def repair_profile(profile, readme=""):
    """Copy before repair; never infer a conversion from an item name or label."""
    profile = profile.model_copy(deep=True)
    changes = []
    documented = documented_conversions(readme)
    if documented:
        keys = {(key(c.product),key(c.unit)) for c in documented}
        previous = {(key(c.product),key(c.unit)):c.factor_to_base for c in profile.units.conversions}
        profile.units.conversions = [c for c in profile.units.conversions if (key(c.product),key(c.unit)) not in keys] + documented
        for c in documented:
            if previous.get((key(c.product),key(c.unit))) != c.factor_to_base:
                changes.append(dict(source='README',field='factor_to_base',product=c.product,unit=c.unit,factor=c.factor_to_base))
    has_details = any(t.role in ('sales','lines') for t in profile.tables)
    for table in profile.tables:
        mapping = profile.mappings.get(table.name)
        if mapping is None:
            continue
        itemized = table.role == 'orders' and not has_details
        for source, columns in mapping.columns.items():
            if table.role == 'unit_conversions':
                # Legacy B profiles reversed the documented base/large columns.
                base = [c for c,h in columns.items() if key(c) in
                        {'donvicoban','donvigoc','dvgoc','baseunit'}]
                large = [c for c,h in columns.items() if key(c) in
                         {'donviquydoi','dvnhap','donvinhap','largeunit'} or
                         (h.field in {'unit','parent_unit'} and 'donvilon' in key(h.description))]
                if len(base) == len(large) == 1 and base[0] != large[0]:
                    for c,target in ((large[0],'unit'),(base[0],'parent_unit')):
                        if columns[c].field != target:
                            columns[c].field = target
                            changes.append(dict(source=source,column=c,field=target))
                continue
            if table.role not in ('sales','lines','orders'):
                continue
            used = {h.field for h in columns.values() if h.field != 'extra'}
            for c,h in columns.items():
                target = SALE_FIELDS.get(key(c)) if table.role in ('sales','lines') or itemized else None
                if h.semantic == 'walkin' and key(c) in {'khach','khachhang','khachhangten','tenkhachhang'}:
                    target = 'customer_name'
                if key(c) in {'gio','giodatdon','orderdatetime'}:
                    target = 'order_ts'
                if h.field == 'extra' and target and target not in used:
                    h.field = target
                    h.kind = ('qty' if target == 'qty' else 'number' if target == 'qty_base'
                              else 'money' if target == 'unit_price' else 'date' if target == 'order_ts' else 'text')
                    used.add(target)
                    changes.append(dict(source=source,column=c,field=target))
            # A header table with explicit item, qty and price is an itemized export.
            if itemized and {'product_name','qty','unit_price'} <= used:
                table.role = 'sales'
                for c,h in columns.items():
                    if h.field == 'goods_total' and key(c) in {'thanhtien','lineamount'}:
                        h.field = 'line_amount'
                        changes.append(dict(source=source,column=c,field='line_amount'))
    return profile, changes


def documented_conversions(readme):
    """Only explicit 'product: 1 large = N small' equations, never packaging names."""
    import re
    from .profile import Conversion
    equations = {}
    conflicts = set()
    for line in str(readme).splitlines():
        match = re.fullmatch(r'\s*[-*]\s+(.+?):\s*1\s+(.+?)\s*=\s*(\d+(?:[.,]\d+)?)\s+(.+?)\s*', line)
        if not match: continue
        product,large,factor,small = match.groups()
        edge = (product.strip(),large.strip())
        value = (float(factor.replace(',','.')),small.strip())
        if value[0] <= 0: continue
        if edge in equations and equations[edge] != value: conflicts.add(edge)
        equations[edge] = value
    resolved = {}
    def resolve(edge,trail):
        if edge in conflicts or edge in trail: raise ValueError('Ambiguous README conversion')
        if edge not in equations: return 1.
        if edge not in resolved:
            factor,small = equations[edge]
            resolved[edge] = factor * resolve((edge[0],small),trail | {edge})
        return resolved[edge]
    result = []
    for edge in equations:
        try: factor = resolve(edge,set())
        except ValueError: continue
        result.append(Conversion(product=edge[0],unit=edge[1],factor_to_base=factor))
    terminals = {(product,small) for (product,_),(_,small) in equations.items() if (product,small) not in equations}
    result += [Conversion(product=p,unit=u,factor_to_base=1) for p,u in sorted(terminals)]
    return result
