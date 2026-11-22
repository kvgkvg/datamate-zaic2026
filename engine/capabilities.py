"""Evidence-only capability checks, independent of a model's reason string."""
from .measures import REGISTRY


def unrecorded_concept(shop, fields):
    """A complete source profile is required; a missing derived view is no proof."""
    profile = shop.metadata.get('profile')
    if not profile or not profile.get('mappings'): return None
    requested = {f.rsplit('.',1)[-1] for f in fields}
    if not requested.intersection({'gender','sex','customer_gender','address','customer_address',
                                  'staff_id','staff','cost_per_unit','active_ingredient','is_rx'}):
        return None
    recorded = shop.__dict__.get('_recorded_fields')
    if recorded is not None:
        return _absent_concept(recorded, requested)
    recorded = set()
    for mapping in profile.get('mappings', {}).values():
        for columns in mapping.get('columns', {}).values():
            for name,column in columns.items():
                if isinstance(column,dict):
                    recorded.add(column.get('field'))
                    # Extension mappings still record source concepts.
                    from canon.attributes import key
                    aliases = {'gender':{'gender','sex','gioitinh'},
                               'address':{'address','diachi'},
                               'staff_id':{'staff','staffname','staffid','nhanvien','manhanvien','tennhanvien'},
                               'cost_per_unit':{'costperunit','costbase','giavon'}}
                    for concept,names in aliases.items():
                        if key(name.removeprefix('x_')) in names: recorded.add(concept)
    for rows in shop.tables.values():
        for row in rows:
            recorded.update(k for k,v in row.items() if v is not None)
    shop._recorded_fields = recorded
    return _absent_concept(recorded, requested)


def _absent_concept(recorded, fields):
    # Structural and derived fields never establish absent source information.
    concepts = {'gender':{'gender','sex','customer_gender'},
                'sex':{'gender','sex','customer_gender'}, 'customer_gender':{'gender','sex','customer_gender'},
                'address':{'address','customer_address'},
                'customer_address':{'address','customer_address'},
                'staff_id':{'staff_id','staff_name'}, 'staff':{'staff_id','staff_name'},
                'cost_per_unit':{'cost_per_unit','cost_base'},
                'active_ingredient':{'active_ingredient'}, 'is_rx':{'is_rx'}}
    for field in fields:
        field = field.rsplit('.',1)[-1]
        if field in concepts and not recorded.intersection(concepts[field]): return field
    return None


def missing_capabilities(shop, measure):
    missing = []
    for capability in REGISTRY[measure].required_capabilities:
        table, _, field = capability.partition('.')
        if table not in shop.tables or (field and not any(r.get(field) is not None for r in shop.tables[table])):
            missing.append(capability)
    if measure == 'stock_at_end' and not any(t in shop.tables for t in ('stock', 'stock_ledger')):
        missing.append('stock/stock_ledger')
    if measure == 'other_tables' and not any(t.startswith(('other:', 'other_')) for t in shop.tables):
        missing.append('other_tables')
    return missing
