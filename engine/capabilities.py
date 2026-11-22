"""Evidence-only capability checks, independent of a model's reason string."""
from .measures import REGISTRY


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
