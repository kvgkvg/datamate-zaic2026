"""Bounded Stage F wire schema and conservative, entry-level collection.

Runtime profiles keep their established map representation. The model emits arrays
with explicit identities so guided decoding never needs arbitrary object keys.
"""
import re

from canon.profile import Conventions

SECTIONS = tuple(Conventions.model_fields)
MAPS = {'grain', 'multi_value_columns', 'composite_columns'}


def column_inventory(context):
    """Only mapped canonical names and stable names of actual extra columns."""
    result = {}
    for table in context['tables']:
        name = table['name']
        columns = context['mappings'].get(name, {}).get('columns', {})
        extras = context['extra_names'].get(name, {})
        result[name] = sorted({hint['field'] if hint['field'] != 'extra' else extras[column]
                              for source in columns.values() for column, hint in source.items()})
    return result


def request_schema(context):
    def obj(properties):
        return dict(type='object', properties=properties, required=list(properties), additionalProperties=False)
    def arr(items, **kw):
        return dict(type='array', items=items, **kw)
    def enum(values):
        return dict(type='string', enum=list(values))
    string = dict(type='string', minLength=1)
    boolean = dict(type='boolean')
    fields = column_inventory(context)
    # Empty sections are the only valid answer when there are no mapped columns.
    fields = {table: cols for table, cols in fields.items() if cols}
    all_cols = sorted({c for cols in fields.values() for c in cols})
    definitions = dict(all_columns=enum(all_cols), tables=enum(fields)) if fields else {}
    all_ref = {'$ref': '#/$defs/all_columns'}
    table_ref = {'$ref': '#/$defs/tables'}
    alternatives = {name: [] for name in SECTIONS}
    if fields:
        ref = all_ref
        keys = arr(ref, maxItems=8)
        base = dict(table=table_ref, evidence=string)
        for grains in (('line', 'ledger_event'), ('order', 'ticket')):
            alternatives['grain'].append(obj(dict(base, column=ref, grain=enum(grains),
                key_columns=dict(keys, minItems=1 if 'order' in grains else 0), revenue=boolean)))
        for inherits in (False, True):
            alternatives['row_kinds'].append(obj(dict(base,
                kind=enum(['goods', 'adjustment', 'fee', 'return', 'note-total-header']),
                patterns=arr(obj(dict(column=ref, pattern=string)), minItems=1, maxItems=8),
                inherit_key=dict(keys, minItems=1 if inherits else 0),
                inherit_fields=arr(ref, maxItems=32 if inherits else 0))))
        alternatives['multi_value_columns'].append(obj(dict(base, column=ref,
            separator=string, meaning=string, amount_allocation=enum(['unspecified', 'equal']))))
        alternatives['composite_columns'].append(obj(dict(base, column=ref, pattern=string,
            components=arr(string, minItems=1, maxItems=8))))
        # A shared actual-column enum keeps the schema small even for exports
        # with many tables. Collection checks each selected table's membership.
        nullable_ref = dict(anyOf=[ref, dict(type='null')])
        alternatives['alias_tables'].append(obj(dict(base, alias_column=ref, canonical_column=ref,
            target_table=table_ref, join_column=all_ref, category_column=nullable_ref,
            target_category_column=string)))
        alternatives['adjustment_links'].append(obj(dict(base, key=dict(keys, minItems=1),
            amount_column=ref, target_table=table_ref, target_key=arr(all_ref, minItems=1, maxItems=8),
            target_column=all_ref, already_net=boolean, operation=enum(['add', 'subtract']))))
    schema = obj({name: arr(dict(anyOf=choices), maxItems=48) if choices else
                dict(type='array', maxItems=0, items=dict(type='string'))
                for name, choices in alternatives.items()})
    if definitions:
        schema['$defs'] = definitions
    return schema


def _entries(section, value):
    """Yield individual runtime-shaped slices; never infer missing identities."""
    if value is None:
        return
    if isinstance(value, list):
        for entry in value:
            if section in ('alias_tables', 'adjustment_links'):
                yield {section: [entry]}
                continue
            if not isinstance(entry, dict):
                yield {section: entry}  # validator records a failed entry
                continue
            entry = dict(entry)
            table = entry.pop('table', None)
            if not isinstance(table, str):
                yield {section: 'Invalid table identity'}
                continue
            if section in MAPS:
                column = entry.pop('column', None)
                if not isinstance(column, str):
                    yield {section: 'Invalid column identity'}
                    continue
                if section == 'grain' and 'key_columns' in entry:
                    entry['key'] = entry.pop('key_columns')
                yield {section: {table: {column: entry}}}
            else:
                patterns = entry.get('patterns')
                if isinstance(patterns, list):
                    # Duplicate columns would silently overwrite a predicate.
                    if (not all(isinstance(p, dict) and set(p) == {'column', 'pattern'}
                                and isinstance(p['column'], str) for p in patterns)
                            or len({p['column'] for p in patterns}) != len(patterns)):
                        yield {section: {table: [entry]}}
                        continue
                    entry['patterns'] = {p['column']: p['pattern'] for p in patterns}
                yield {section: {table: [entry]}}
    elif isinstance(value, dict) and section in MAPS:
        for table, columns in value.items():
            if isinstance(columns, dict):
                for column, entry in columns.items():
                    if entry is not None:
                        yield {section: {table: {column: entry}}}
            elif columns is not None:
                yield {section: {table: columns}}
    elif isinstance(value, dict) and section == 'row_kinds':
        for table, rules in value.items():
            if isinstance(rules, list):
                for rule in rules:
                    if rule is not None:
                        yield {section: {table: [rule]}}
            elif rules is not None:
                yield {section: {table: rules}}
    else:
        yield {section: value}


def collect_sample(data, profile, *, readme=None, frames=None, decisions=None, reference_profile=None):
    """Salvage independent entries, rejecting ambiguous/malformed declarations.

    Returns runtime conventions plus rejected-entry messages for diagnostics.
    Raw headers are intentionally never guessed into canonical references.
    """
    from canon.conventions import validate_references
    if not isinstance(data, dict):
        raise ValueError('F response must be an object')
    if reference_profile is None and readme is not None:
        from canon.repair import repair_profile
        reference_profile, _ = repair_profile(profile, readme)
    output = Conventions().model_dump()
    rejected = [f'Unknown convention section: {key}' for key in data if key not in SECTIONS]
    for section in SECTIONS:
        for part in _entries(section, data.get(section)):
            try:
                candidate = Conventions.model_validate(part)
                validate_references(profile, candidate)
                if reference_profile is not None: validate_references(reference_profile, candidate)
                value = candidate.model_dump()[section]
                if readme is not None or frames is not None:
                    from canon.evidence import verify_span, data_reason
                    if section in MAPS:
                        table = next(iter(value)); column = next(iter(value[table])); entry = value[table][column]
                    elif section == 'row_kinds':
                        table = next(iter(value)); column = None; entry = value[table][0]
                    else:
                        table = value[0]['table']; column = None; entry = value[0]
                    if readme is not None: verify_span(profile, section, table, column, entry, readme)
                    reason = data_reason(section, table, column, entry, frames() if callable(frames) else frames, profile) if frames is not None else 'README evidence verified'

                if section in MAPS:
                    for table, columns in value.items():
                        target = output[section].setdefault(table, {})
                        if set(target) & set(columns):
                            raise ValueError('Duplicate convention column')
                        target.update(columns)
                elif section == 'row_kinds':
                    for table, rules in value.items():
                        output[section].setdefault(table, []).extend(rules)
                else:
                    output[section].extend(value)
                if decisions is not None: decisions.append(dict(section=section, entry=part, accepted=True, reason=reason if readme is not None or frames is not None else 'structural validation'))
            except (ValueError, TypeError, KeyError, AttributeError, re.error) as exc:
                rejected.append(f'{section}: {str(exc).splitlines()[0]}')
                if decisions is not None: decisions.append(dict(section=section, entry=part, accepted=False, reason=str(exc).splitlines()[0]))
    # A response containing only rejected declarations is unusable, rather than
    # a vote claiming that no conventions exist. Explicit empty objects are valid.
    if rejected and not any(output.values()):
        raise ValueError('; '.join(rejected))
    return output, rejected
