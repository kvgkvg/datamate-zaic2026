"""Measure aggregation at declared grain, without allocating invoice money."""
from .errors import Unanswerable


def rows_once(rows, field):
    seen = {}
    result = []
    for row in rows:
        grain = (row.get('convention_grain') or {}).get(field, {})
        if grain.get('grain') not in ('order','ticket'):
            result.append(row)
            continue
        keys = grain.get('key', [])
        key = tuple(row.get(k) for k in keys)
        if not keys or any(v is None for v in key): raise Unanswerable('Missing convention grain key')
        signature = (field, tuple(keys), key)
        if signature in seen:
            if seen[signature] != row.get(field): raise Unanswerable('Conflicting repeated measure')
        else:
            seen[signature] = row.get(field)
            result.append(row)
    return result


def revenue_rows(rows, *, item_selection=False):
    result = []
    for row in rows:
        grains = row.get('convention_grain') or {}
        fields = [f for f,g in grains.items() if g.get('revenue')]
        if len(fields) > 1: raise Unanswerable('Ambiguous README revenue source')
        field = fields[0] if fields else 'line_amount'
        rule = grains.get(field,{})
        if item_selection and rule.get('grain') in ('order','ticket'):
            raise Unanswerable('Invoice amount has no recorded allocation to items')
        if field != 'line_amount':
            row = dict(row, line_amount=row.get(field), convention_grain={**grains,'line_amount':rule})
        result.append(row)
    return result


def explode(rows, field, *, money=False):
    result = []
    for row in rows:
        rule = (row.get('convention_multi') or {}).get(field)
        if not rule:
            result.append(row)
            continue
        value = row.get(field)
        parts = [p.strip() for p in str(value).split(rule['separator']) if p.strip()] if value is not None else []
        if money and len(parts)>1 and rule.get('amount_allocation') != 'equal':
            raise Unanswerable('Multi-value ticket amount has no allocation')
        for part in parts:
            child = dict(row, **{field:part})
            if money and rule.get('amount_allocation') == 'equal':
                for amount in ('line_amount','payable_total','goods_total'):
                    if child.get(amount) is not None: child[amount] /= len(parts)
            result.append(child)
    return result


def provenance(shop, spec):
    """Conservative query-table dependencies, including scalar child outputs."""
    from .measures import REGISTRY
    measure = REGISTRY.get(spec.measure)
    caps = measure.required_capabilities if measure else ()
    roles = {t['name']:('lines' if t['role']=='sales' else t['role'])
             for t in shop.metadata.get('profile',{}).get('tables',[])}
    roles = {**shop.metadata.get('convention_table_roles',{}), **roles}
    used = {cap.split('.')[0] for cap in caps}
    if spec.params.get('table'): used.add(spec.params['table'])
    result = [c for c in shop.metadata.get('diagnostics',{}).get('conventions',[])
              if c.get('role',roles.get(c['table'],c['table'])) in used or 'other:'+c['table'] in used or 'other_'+c['table'] in used]
    for output in spec.outputs or ([] if spec.series is None else [spec.series]):
        child = spec.model_copy(deep=True)
        child.outputs = child.series = None
        child.measure = output.measure
        result += [c for c in provenance(shop,child) if c not in result]
    return result
