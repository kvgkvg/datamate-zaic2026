"""Fail-closed README and measured-data gates for Stage F declarations."""
import re
import unicodedata
import pandas as pd
from canon.builder import extra_names, present


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', str(text)).casefold().split())


def references(section, table, column, entry):
    refs = [(table, column)] if column else []
    if section == 'grain': refs += [(table, c) for c in entry['key']]
    if section == 'row_kinds':
        refs += [(table, c) for c in [*entry['patterns'], *entry.get('inherit_key', []), *entry.get('inherit_fields', [])]]
    if section == 'alias_tables':
        refs += [(entry['table'], c) for c in [entry['alias_column'], entry['canonical_column']]]
        refs += [(entry['target_table'], entry['join_column'])]
        if entry.get('category_column'): refs.append((entry['table'], entry['category_column']))
    if section == 'adjustment_links':
        refs += [(entry['table'], c) for c in [*entry['key'], entry['amount_column']]]
        refs += [(entry['target_table'], c) for c in [*entry['target_key'], entry['target_column']]]
    return refs


def verify_span(profile, section, table, column, entry, readme):
    span = normalized(entry.get('evidence', ''))
    if not span or span not in normalized(readme):
        raise ValueError('evidence must be a verbatim README span')
    for name, field in references(section, table, column, entry):
        mapping = profile.mappings[name].columns
        extras = extra_names(sorted({c for cols in mapping.values() for c in cols}))
        mentions = [text for cols in mapping.values() for raw, hint in cols.items()
                    if (hint.field if hint.field != 'extra' else extras[raw]) == field
                    for text in (raw, hint.description) if str(text).strip()]
        if not any(re.search(r'(?<!\w)' + re.escape(normalized(text)) + r'(?!\w)', span) for text in mentions):
            raise ValueError(f'evidence does not mention header/description for {name}.{field}')


def data_reason(section, table, column, entry, frames, profile):
    """Return measured acceptance reason or raise; no labels or shop identities."""
    for name, field in references(section, table, column, entry):
        if name not in frames or field not in frames[name]:
            raise ValueError(f'reference unavailable after deterministic mapping repair: {name}.{field}')
    frame = frames[table or entry.get('table')]
    if not len(frame): raise ValueError('no rows to verify')
    def populated(field):
        return frame.get(field, pd.Series(None, index=frame.index, dtype=object)).map(present)
    if section == 'row_kinds' and entry['kind'] not in ('goods', 'return'):
        mask = pd.Series(True, index=frame.index)
        for field, pattern in entry['patterns'].items():
            mask &= frame[field].map(lambda v: bool(re.search(pattern, str(v) if present(v) else '', re.I)))
        if not mask.any(): raise ValueError('row predicate matches no rows')
        qty = populated('qty'); product = populated('product_id') | populated('product_name')
        amount = populated('line_amount') | populated('amount') | populated('payable_total')
        outside = pd.Series(False, index=frame.index)
        for t in profile.tables:
            if t.role != 'products' or t.name not in frames: continue
            catalog = frames[t.name]
            for field, target in [('product_id','product_id'),('product_name','name')]:
                if field in frame and target in catalog and catalog[target].map(present).any():
                    outside |= populated(field) & ~frame[field].isin(catalog[target].dropna())
        nongoods = (~qty | ~product) | outside
        # An unrelated exclusion elsewhere in a long README cannot authorize
        # deleting populated goods. Require the predicate value in the same
        # short clause as the exclusion; complex predicates fail closed.
        span = normalized(entry.get('evidence',''))
        def describes(clause):
            if len(clause) > 500 or not re.search(r'không phải (?:dòng )?hàng|không tính.*hàng|not goods|non.goods|exclude.*goods', clause):
                return False
            for pattern in entry['patterns'].values():
                if pattern == '^$':
                    if not re.search(r'trống|empty|blank|missing', clause): return False
                else:
                    literal = pattern.removeprefix('^').removesuffix('$')
                    if not literal or re.search(r'[\[\](){}*+?\\|]', literal) or not re.search(r'(?<!\w)' + re.escape(normalized(literal)) + r'(?!\w)', clause):
                        return False
            return True
        explicit = any(describes(clause) for clause in re.split(r'[.!?;\n]', span))
        if not explicit and (mask.mean() > .05 or (qty & product & amount & mask).any()):
            raise ValueError(f'destructive non-goods rule: share={mask.mean():.4f}, populated goods={int((qty & product & amount & mask).sum())}')
        if not explicit and nongoods[mask].mean() < .98: raise ValueError('matched rows do not look like non-goods (98% required)')
        return f'non-goods verified: {int(mask.sum())}/{len(frame)} rows'
    if section == 'grain' and entry.get('revenue'):
        if column in entry.get('key',[]) or column.endswith('_id'):
            raise ValueError('identifier cannot be a revenue measure')
        values=frame[column].loc[frame[column].map(present)]
        if values.empty or pd.to_numeric(values,errors='coerce').notna().mean() < .98:
            raise ValueError('revenue measure is not numeric in at least 98% of observed values')
    if section == 'grain' and entry['grain'] in ('line','ledger_event'):
        raise ValueError('default grain declaration cannot override deterministic arithmetic repair')
    if section == 'grain' and entry['grain'] in ('order','ticket'):
        keys = entry['key']
        if keys != ['order_id']: raise ValueError('order/ticket key must be mapped order_id, not line columns')
        valid = frame[keys].apply(lambda s:s.map(present)).all(axis=1)
        groups = frame.loc[valid].groupby(keys, dropna=False)[column]
        repeated = groups.size().gt(1)
        if not repeated.any(): raise ValueError('no repeated key groups to verify grain')
        if groups.count().gt(0).mean() < .98: raise ValueError('grain groups lack observed values')
        constant = groups.nunique(dropna=False).le(1)
        if constant.mean() < .98 or constant[repeated].mean() < .98:
            raise ValueError('amount not constant in >=98% of key groups')
        return f'constant groups={constant.mean():.6f}'
    if section in ('composite_columns','multi_value_columns'):
        values = frame[column].loc[frame[column].map(present)].astype(str)
        if values.empty: raise ValueError('no non-null values')
        description = ' '.join(h.description+' '+raw for cols in profile.mappings[table].columns.values()
                               for raw,h in cols.items() if (h.field if h.field!='extra' else extra_names(sorted({c for cs in profile.mappings[table].columns.values() for c in cs}))[raw]) == column)
        if values.str.contains(r'https?://',regex=True).mean() > .1 or re.search(r'url|image|hình ảnh|ảnh',description,re.I):
            raise ValueError('URL/image lists have no supported measure')
        if section == 'composite_columns':
            if not re.search(r'(?<!\\)(?:\[|\.|\\[dwsDWS])', entry['pattern']):
                raise ValueError('literal composite pattern has no variable field')
            regex = re.compile(entry['pattern'])
            captures = values.map(lambda s: regex.search(s))
            matched = captures.notna()
            if matched.mean() < .8: raise ValueError('composite coverage below 80%')
            if values[matched].nunique() < 3: raise ValueError('literal/low-diversity composite')
            if any(c in frame for c in entry['components']): raise ValueError('composite overwrites recorded column')
        else:
            matched = values.map(lambda s: entry['separator'] in s and len([v for v in s.split(entry['separator']) if v.strip()]) > 1)
            if matched.mean() < .8: raise ValueError('multi-value coverage below 80%')
        return f'pattern coverage={matched.mean():.6f}'
    if section == 'adjustment_links':
        if entry['table'] == entry['target_table'] and entry['amount_column'] == entry['target_column'] and entry['key'] == entry['target_key']:
            raise ValueError('self-adjustment of the same amount and keys is not independent evidence')
        source = frame; target = frames[entry['target_table']]
        # Independent recorded gross/net amounts are necessary; payments alone
        # cannot establish that a target is net of discounts or returns.
        gross = next((c for c in ('goods_total','gross_total') if c in target and c != entry['target_column']),None)
        net = next((c for c in ('payable_total','net_total') if c in target and c != entry['target_column']),None)
        if gross is None and (entry['already_net'] or net is None):
            raise ValueError('no independent recorded gross/net amount to verify adjustment')
        source = source.copy()
        source['_adjustment'] = pd.to_numeric(source[entry['amount_column']],errors='coerce')
        valid_keys = source[entry['key']].apply(lambda s:s.map(present)).all(axis=1)
        grouped = source.loc[valid_keys].groupby(entry['key'],dropna=False)['_adjustment']
        sums = grouped.sum(min_count=1).where(grouped.count().eq(grouped.size()))
        measured = target.merge(sums.rename('_adjustment'),left_on=entry['target_key'],right_index=True,how='inner')
        if measured.empty: raise ValueError('no matching adjustment keys')
        t = pd.to_numeric(measured[entry['target_column']],errors='coerce')
        sign = 1 if entry['operation']=='add' else -1
        if entry['already_net']:
            expected = pd.to_numeric(measured[gross],errors='coerce') + sign * measured['_adjustment']
        elif net is not None:
            expected = pd.to_numeric(measured[net],errors='coerce') - sign * measured['_adjustment']
        else:
            expected = pd.to_numeric(measured[gross],errors='coerce')
        ok = (t-expected).abs().le(1) & measured['_adjustment'].notna() & expected.notna() & t.notna()
        if ok.mean() < .98: raise ValueError('adjustment arithmetic consistency below 98%')
        return f'adjustment consistency={ok.mean():.6f}'
    return 'structural references verified; no additional section-specific data constraint'


def mapped_frames(profile, raw, readme='', *, metadata=False):
    from canon.builder import _mapped
    from canon.money import unit_scale
    from canon.repair import repair_profile
    p,_ = repair_profile(profile,readme)
    p.extra_columns = {}
    frames, details = {}, {}
    from copy import deepcopy
    for table in p.tables:
        metrics = []
        frames[table.name] = _mapped(p,table,raw,metrics,unit_scale(readme))
        details[table.name] = dict(metrics=metrics, descriptions=deepcopy(p.extra_columns.get(table.name,{})))
    if metadata:
        identity = p.model_dump(exclude={'conventions','confidence','extra_columns','convention_decisions'})
        return frames, dict(tables=details, identity=identity)
    return frames


def write_gate_report(profile, path):
    from pathlib import Path
    lines = [f'# Convention gate: {profile.shop}', '',
             'Only accepted declarations in enabled sections reach the saved profile.', '']
    for decision in profile.convention_decisions:
        lines.append(f"- {decision['section']}: {'ACCEPT' if decision['accepted'] else 'REJECT'} — {decision['reason']}")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text('\n'.join(lines)+'\n')
