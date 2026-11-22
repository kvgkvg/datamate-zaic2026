"""Deterministic syntax repairs; never consult questions, dates of today, or answers."""
from copy import deepcopy
import json
import re
from .query import QuerySpec


def required_nullable_schema(schema):
    """Keep enums/references intact while requiring every declared object property."""
    schema = deepcopy(schema)
    def visit(node):
        if isinstance(node, list):
            for value in node: visit(value)
        elif isinstance(node, dict):
            for value in list(node.values()): visit(value)
            if 'properties' in node:
                required = set(node.get('required', []))
                for name, prop in node['properties'].items():
                    if name not in required and not (prop.get('type') == 'null' or
                            any(v.get('type') == 'null' for v in prop.get('anyOf', []))):
                        node['properties'][name] = {'anyOf': [prop, {'type': 'null'}]}
                node['required'] = list(node['properties'])
    visit(schema)
    return schema


def repair_spec(raw):
    schema = QuerySpec.model_json_schema()
    changes = []
    def clean(value, node, path):
        if '$ref' in node: node = schema['$defs'][node['$ref'].split('/')[-1]]
        if 'anyOf' in node:
            node = next((n for n in node['anyOf'] if n.get('type') != 'null'), {})
            if '$ref' in node: node = schema['$defs'][node['$ref'].split('/')[-1]]
        if value is None: return value
        if isinstance(value, dict) and 'properties' in node:
            props = node['properties']; output = {}
            for key, item in value.items():
                if key not in props:
                    changes.append(path+'.'+key+':drop_unknown'); continue
                # Nullable schema defaults must still validate as the original type.
                prop = props[key]
                nullable = any(v.get('type') == 'null' for v in prop.get('anyOf', []))
                if item is None and key not in node.get('required', []) and not nullable:
                    changes.append(path+'.'+key+':default'); continue
                output[key] = clean(item, prop, path+'.'+key)
            if node.get('title') == 'PeriodSpec':
                kind = output.get('kind'); date = output.get('date')
                original_month = (output.get('year'),output.get('month'),date)
                if kind == 'month' and isinstance(date, str) and re.fullmatch(r'\d{4}-\d{2}(?:-\d{2})?', date):
                    if output.get('year') is None: output['year'] = int(date[:4])
                    if output.get('month') is None: output['month'] = int(date[5:7])
                    if len(date) == 7: output.pop('date')
                    if original_month != (output.get('year'),output.get('month'),output.get('date')):
                        changes.append(path+':month_from_date')
                if kind == 'day' and not output.get('date'):
                    within = output.get('within') or {}
                    if within.get('start') and within.get('start') == within.get('end'):
                        output['date'] = within['start']; changes.append(path+':day_from_range')
            return output
        if isinstance(value, list) and 'items' in node:
            return [clean(item, node['items'], path+f'[{i}]') for i,item in enumerate(value)]
        return deepcopy(value)
    output = clean(raw, schema, 'spec')
    from .measures import REGISTRY
    measure = REGISTRY.get(output.get('measure'))
    # Use registry shape only when the model omitted the output contract.
    if measure and measure.name == 'most_popular_item':
        limit = (output.get('params') or {}).get('limit')
        if isinstance(limit, int) and not isinstance(limit, bool) and limit >= 1 and not output.get('rank'):
            output['rank'] = {'k': limit}
            output['params'].pop('limit')
            changes.append('spec.rank:explicit_limit')
    if measure and not output.get('output'):
        kind = measure.output_kind
        type_ = ('percent' if output.get('compare_op') in ('pct_change','share_of_total') else
                 'list' if measure.default_aggregation == 'list' else
                 'percent' if kind == 'percent' else 'date' if kind == 'date' else
                 'list' if kind == 'name' and ((output.get('rank') or {}).get('k') or 1) > 1 else
                 'string' if kind == 'name' else 'number')
        output['output'] = {'type': type_}
        changes.append('spec.output:registry_default')
    return output, changes


def parse_sample(row):
    # Raw content retains omitted defaults; old stored errors must be revalidated.
    raw = json.loads(row['content']) if row.get('content') else row['spec']
    repaired, changes = repair_spec(raw)
    return QuerySpec.model_validate(repaired), changes
