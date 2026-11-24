"""Label-free shop quality and conservative measure dependency features."""
from engine.measures import REGISTRY

SALES = {'revenue','avg_order_value','gross_profit','net_profit','customer_group_share',
         'payment_method_revenue','channel_revenue','customer_group_revenue'}
QUANTITY = {'qty_sold_base','most_popular_item','price_increase_effect'}


def shop_quality(shop):
    cached = getattr(shop, '_quality_features', None)
    if cached is not None:
        return cached
    diagnostics = shop.metadata.get('diagnostics', {})
    metrics = diagnostics.get('parse', [])
    total = sum(m.get('retained_total', m.get('total', 0)) for m in metrics)
    failed = sum(m.get('retained_failed', m.get('total', 0)-m.get('parsed', 0)) for m in metrics)
    lines = shop.tables.get('lines', [])
    goods = [r for r in lines if not r.get('is_non_goods')]
    cached = dict(qty_base_missing_ratio=sum(r.get('qty_base') is None for r in lines)/max(1,len(lines)),
                  goods_qty_base_missing_ratio=sum(r.get('qty_base') is None for r in goods)/max(1,len(goods)),
                  parse_failure_ratio=failed/max(1,total), warning_count=len(diagnostics.get('warnings', [])))
    bad = set()
    available = set()
    for role, rows in shop.tables.items():
        if not rows or role.startswith('other'): continue
        for field in set().union(*(r.keys() for r in rows)):
            if any(r.get(field) is None for r in rows): bad.add((role,field))
            if any(r.get(field) is not None for r in rows): available.add((role,field))
    roles = {t['name']:t['role'] for t in shop.metadata.get('profile',{}).get('tables',[])}
    for metric in metrics:
        if metric.get('retained_failed',metric.get('total',0)-metric.get('parsed',0)):
            role = roles.get(metric.get('table'),metric.get('table'))
            bad.add(('lines' if role == 'sales' else role,metric.get('field')))
    shop._quality_bad_fields = bad
    shop._quality_available_fields = available
    shop._quality_features = cached
    return cached


def conversion_dependencies(spec):
    """Conversion tables are an explicit dependency of packaging measures."""
    measure = REGISTRY.get(spec.measure)
    deps = set()
    if measure and 'unit_conversions' in measure.required_capabilities:
        deps.update(('unit_conversions',field) for field in ('product','unit','factor_to_base'))
    for output in spec.outputs or ([] if spec.series is None else [spec.series]):
        child = spec.model_copy(deep=True)
        child.outputs = child.series = None
        child.measure = output.measure
        deps.update(conversion_dependencies(child))
    return deps


def measure_quality(shop, spec):
    features = dict(shop_quality(shop))
    deps = conversion_dependencies(spec)
    measure = REGISTRY.get(spec.measure)
    for cap in measure.required_capabilities if measure else ():
        if '.' in cap: deps.add(tuple(cap.split('.',1)))
    caps = measure.required_capabilities if measure else ()
    if 'orders' in caps and 'payments' in caps:
        deps.update({('orders','payable_total'),('orders','order_date'),('orders','status'),
                     ('orders','payment_method'),('payments','pay_date'),('payments','amount')})
    if any(c.startswith('purchases') for c in caps):
        deps.add(('purchases','date'))
        if spec.measure == 'purchase_total':
            field = 'line_amount' if ('purchases','line_amount') in shop._quality_available_fields else 'receipt_total'
            deps.add(('purchases',field))
    if spec.measure.startswith('stock_') or spec.measure in {'out_of_stock_items','out_of_stock_count'}:
        role,field = ('stock','qty_base') if shop.tables.get('stock') else ('stock_ledger','balance')
        deps.add((role,field))
    if spec.measure == 'stock_value': deps.add(('products','cost_base'))
    if spec.measure == 'price_on': deps.update({('lines','unit_price'),('lines','qty_base'),('lines','qty')})
    if spec.measure == 'net_profit': deps.update({('expenses','amount'),('expenses','date')})
    if spec.measure in SALES: deps.add(('lines','line_amount'))
    if spec.measure in QUANTITY: deps.add(('lines','qty_base'))
    if spec.measure in {'cogs','gross_profit','net_profit'}:
        deps.update({('lines','qty'),('lines','cost_per_unit')})
    if spec.measure in SALES | QUANTITY | {'order_count','cancelled_order_count','returned_order_count','distinct_customers'}:
        deps.update({('orders','order_date'),('orders','status')})
    if spec.period.kind != 'all_data':
        for role,field in (('purchases','date'),('payments','pay_date'),('expenses','date')):
            if any(cap.startswith(role) for cap in (measure.required_capabilities if measure else ())): deps.add((role,field))
    fields = [f.dim for f in spec.filters] + spec.group_by
    if spec.params.get('field'): fields.append(spec.params['field'])
    for field in fields:
        for role in ('orders','lines','products'):
            if any(field in r for r in shop.tables.get(role,[])[:1]): deps.add((role,field))
    features['dependency_quality_failed'] = any(
        (role,field) in shop._quality_bad_fields or not shop.tables.get(role) or
        (role,field) not in shop._quality_available_fields
        for role,field in deps)
    features['quality_dependencies'] = sorted('.'.join(d) for d in deps)
    roles = {t['name']:('lines' if t['role']=='sales' else t['role'])
             for t in shop.metadata.get('profile',{}).get('tables',[])}
    used_tables = {cap.split('.')[0] for cap in caps} | {r for r,_ in deps}
    if spec.params.get('table'): used_tables.add(spec.params['table'])
    applied = shop.metadata.get('diagnostics',{}).get('conventions',[])
    features['conventions_applied'] = [c for c in applied if c.get('role',roles.get(c['table'],c['table'])) in used_tables
        or 'other:'+c['table'] in used_tables or 'other_'+c['table'] in used_tables]
    features['convention_dependency'] = bool(features['conventions_applied'])
    # Multi-value answers can depend on different measures in their children.
    outputs = spec.outputs or ([] if spec.series is None else [spec.series])
    for output in outputs:
        child = spec.model_copy(deep=True)
        child.outputs = child.series = None
        child.measure = output.measure
        if hasattr(output, 'filters'): child.filters += output.filters
        quality = measure_quality(shop,child)
        features['dependency_quality_failed'] |= quality['dependency_quality_failed']
        features['quality_dependencies'] = sorted(set(features['quality_dependencies']) | set(quality['quality_dependencies']))
        features['convention_dependency'] |= quality['convention_dependency']
        features['conventions_applied'] += [c for c in quality['conventions_applied'] if c not in features['conventions_applied']]
    return features
