"""Execute validated README conventions; absence preserves legacy semantics."""
import re
import pandas as pd
from canon.builder import extra_names, present


def validate_references(profile, conventions):
    tables = {t.name:t for t in profile.tables}
    fields = {}
    for name, table in tables.items():
        mapping = profile.mappings.get(name)
        columns = mapping.columns if mapping else {}
        extras = extra_names(sorted({c for cols in columns.values() for c in cols}))
        fields[name] = {h.field if h.field != 'extra' else extras[c]
                        for cols in columns.values() for c,h in cols.items()}
    def check(table, columns):
        if table not in fields or set(columns) - fields[table]:
            raise ValueError(f'Unknown convention reference: {table}: {columns}')
    for table, columns in conventions.grain.items():
        check(table, columns)
        for value in columns.values(): check(table, value.key)
    for table, rules in conventions.row_kinds.items():
        for rule in rules:
            check(table, [*rule.patterns, *rule.inherit_key, *rule.inherit_fields])
            if rule.inherit_fields and not rule.inherit_key:
                raise ValueError('Inheritance requires an invoice key')
            for pattern in rule.patterns.values():
                regex = re.compile(pattern, re.I)
                # Match execution uses re.search, so zero-width matches on text
                # and universal nonempty matches cannot classify row kinds.
                # ^$ remains useful for an explicitly missing cell.
                probes = ('Alpha', '0', ' ', '!', 'Tiền')
                if not pattern or all(regex.search(value) for value in probes):
                    raise ValueError('Degenerate row-kind pattern matches arbitrary text')
                if regex.search('') and any(
                        (match := regex.search(value)) is not None and match.start() == match.end()
                        for value in probes):
                    raise ValueError('Degenerate row-kind pattern matches empty text within values')
    for alias in conventions.alias_tables:
        check(alias.table, [alias.alias_column, alias.canonical_column] + ([alias.category_column] if alias.category_column else []))
        check(alias.target_table, [alias.join_column])
    for table, columns in conventions.multi_value_columns.items(): check(table, columns)
    for table, columns in conventions.composite_columns.items():
        check(table, columns)
        for value in columns.values():
            if re.compile(value.pattern).groups != len(value.components):
                raise ValueError('Composite capture count must match components')
    for link in conventions.adjustment_links:
        check(link.table, [*link.key, link.amount_column])
        check(link.target_table, [*link.target_key, link.target_column])


def local(frame, table, conventions, applied):
    """Classify before header reduction, then inherit from the complete invoice."""
    frame = frame.copy()
    rules = conventions.row_kinds.get(table, [])
    if rules:
        kinds = pd.Series('goods', index=frame.index)
        claimed = pd.Series(False, index=frame.index)
        for rule in rules:
            mask = pd.Series(True, index=frame.index)
            for field, pattern in rule.patterns.items():
                values = frame.get(field, pd.Series(None,index=frame.index,dtype=object))
                mask &= values.map(lambda v: bool(re.search(pattern, str(v) if present(v) else '', re.I)))
            if (claimed & mask & kinds.ne(rule.kind)).any():
                raise ValueError('Conflicting row-kind rules')
            kinds.loc[mask] = rule.kind
            claimed |= mask
        frame['_convention_row_claimed'] = claimed
        frame['row_kind'] = kinds
        frame['is_non_goods'] = ~kinds.isin(['goods', 'return'])
        if kinds.eq('return').any():
            frame.loc[kinds.eq('return'), 'status'] = 'returned'
        for rule in rules:
            if not rule.inherit_fields: continue
            goods = frame.loc[kinds.eq('goods')]
            for field in rule.inherit_fields:
                if field not in goods: continue
                groups = goods.groupby(rule.inherit_key, dropna=False)[field]
                values = groups.agg(lambda xs: next(iter(xs.dropna().unique())) if xs.dropna().nunique() == 1 else None)
                for idx in frame.index[kinds.eq(rule.kind)]:
                    key = tuple(frame.at[idx,k] for k in rule.inherit_key)
                    if not all(present(v) for v in key): continue
                    key = key[0] if len(key) == 1 else key
                    if not present(frame.at[idx,field]): frame.at[idx,field] = values.get(key)
        frame = frame.loc[~kinds.eq('note-total-header')].copy()
        applied.append(dict(table=table, convention='row_kinds', rows=int(claimed.sum())))
    grains = {field:rule.model_dump() for field,rule in conventions.grain.get(table,{}).items()}
    if 'qty' in grains and 'qty_base' not in grains:
        grains['qty_base'] = grains['qty']
    if grains:
        frame['convention_grain'] = [grains for _ in range(len(frame))]
        applied.append(dict(table=table, convention='grain', fields=list(grains)))
    multi = conventions.multi_value_columns.get(table,{})
    if multi:
        frame['convention_multi'] = [{k:v.model_dump() for k,v in multi.items()} for _ in range(len(frame))]
        applied.append(dict(table=table, convention='multi_value_columns', fields=list(multi)))
    for field, rule in conventions.composite_columns.get(table,{}).items():
        extracted = frame[field].fillna('').astype(str).str.extract(rule.pattern)
        for i, component in enumerate(rule.components):
            if component in frame: raise ValueError('Composite component would overwrite a recorded column')
            frame[component] = extracted[i]
        applied.append(dict(table=table, convention='composite_columns', field=field))
    return frame


def joins(frames, conventions, applied):
    for rule in conventions.alias_tables:
        source, target = frames[rule.table], frames[rule.target_table]
        # Ambiguous abbreviations remain unresolved; do not pick an arbitrary name.
        lookup = {}
        for row in source.to_dict('records'):
            alias, name = row.get(rule.alias_column), row.get(rule.canonical_column)
            if present(alias) and present(name):
                lookup.setdefault(str(alias).strip().casefold(), set()).add((name,row.get(rule.category_column)))
        aliases = []
        if rule.category_column and rule.target_category_column not in target:
            target[rule.target_category_column] = None
        for idx,row in target.iterrows():
            raw = row.get(rule.join_column)
            candidates = lookup.get(str(raw).strip().casefold(), set())
            aliases.append([raw] if len(candidates) == 1 else [])
            if len(candidates) != 1: continue
            name, category = next(iter(candidates))
            target.at[idx,rule.join_column] = name
            if rule.category_column and present(category): target.at[idx,rule.target_category_column] = category
        alias_field = 'convention_aliases_' + rule.join_column
        target[alias_field] = aliases
        applied.append(dict(table=rule.target_table, convention='alias_tables', field=rule.join_column))
    for rule in conventions.adjustment_links:
        source, target = frames[rule.table], frames[rule.target_table]
        if not rule.already_net:
            values = source.groupby(rule.key,dropna=False)[rule.amount_column].agg(lambda xs: xs.sum() if xs.notna().all() else float('nan'))
            for idx,row in target.iterrows():
                key = tuple(row.get(k) for k in rule.target_key)
                if not all(present(v) for v in key): continue
                key = key[0] if len(key) == 1 else key
                amount = values.get(key,0)
                old = row.get(rule.target_column)
                if present(old): target.at[idx,rule.target_column] = old + amount * (1 if rule.operation == 'add' else -1)
        applied.append(dict(table=rule.target_table, convention='adjustment_links', field=rule.target_column, already_net=rule.already_net))
