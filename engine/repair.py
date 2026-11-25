"""Deterministic syntax repairs; never consult questions, dates of today, or answers."""
from copy import deepcopy
import calendar
import json
import re
from .query import QuerySpec

DIM_ALIASES = {'customer_name':'customer', 'product_name':'product',
               'staff_name':'staff_id', 'staff':'staff_id', 'category_name':'category',
               'ingredient':'active_ingredient'}


def sample_json(row):
    """Accept fences/preambles or missing closing braces, never invent values."""
    if not row.get('content'): return deepcopy(row['spec'])
    content = row['content'].strip()
    # Ignore a completed reasoning block; an unfinished one is not a plan.
    if '</think>' in content: content = content.split('</think>', 1)[1]
    start = content.find('{')
    if start < 0: raise ValueError('No JSON object')
    content = content[start:]
    decoder = json.JSONDecoder()
    try: return decoder.raw_decode(content)[0]
    except json.JSONDecodeError as original:
        stack = []; quoted = escaped = False
        for i, char in enumerate(content):
            if quoted:
                if escaped: escaped = False
                elif char == '\\': escaped = True
                elif char == '"': quoted = False
            elif char == '"': quoted = True
            elif char in '{[': stack.append('}' if char == '{' else ']')
            elif char in '}]':
                if not stack or stack.pop() != char: raise original
        if not quoted and stack:
            try: return json.loads(content.rstrip()+''.join(reversed(stack)))
            except json.JSONDecodeError: pass
        raise original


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


def canonicalize_multi(raw):
    """Let the declared answer format own multi-value semantics, before cleaning."""
    changes = []
    def visit(plan, path):
        if not isinstance(plan, dict): return deepcopy(plan)
        plan = deepcopy(plan)
        # Explicit reductions own their shape. Do not resolve incompatible
        # fields or discard sequences before strict QuerySpec validation.
        if plan.get('reduction') is not None: return plan
        outputs, series = plan.get('outputs'), plan.get('series')
        if outputs is not None and series is not None:
            use_series = isinstance(series, dict) and series.get('unit') and series.get('count')
            loser = 'outputs' if use_series else 'series'
            plan[loser] = None
            changes.append(path+'.'+loser+':prefer_series' if use_series else path+'.series:prefer_outputs')
            outputs, series = plan.get('outputs'), plan.get('series')
        if isinstance(outputs, list):
            outputs = [visit(child, path+f'.outputs[{i}]') for i, child in enumerate(outputs)]
            plan['outputs'] = outputs
        # Tables require named columns and object rows (rulebook §9), not a
        # sequence of independent scalar answers.
        if (plan.get('output') or {}).get('type', 'number') != 'list':
            if isinstance(outputs, list) and len(outputs) == 1 and isinstance(outputs[0], dict):
                for key, value in outputs[0].items():
                    if key not in ('output', 'outputs', 'series') and plan.get(key) in (None, '', [], {}):
                        plan[key] = deepcopy(value)
                        changes.append(path+'.'+key+':from_single_output')
            for key in ('outputs', 'series'):
                if plan.get(key) is not None:
                    plan[key] = None
                    changes.append(path+'.'+key+':scalar_output')
        elif isinstance(outputs, list):
            for child in outputs:
                if isinstance(child, dict) and ((child.get('output') or {}).get('type', 'number') in ('list', 'table')
                        or any(child.get(k) for k in ('compare_op', 'compare_to', 'group_by', 'rank', 'threshold'))):
                    raise ValueError('Multi-value plans require scalar children')
        return plan
    return visit(raw, 'spec'), changes


def repair_spec(raw):
    schema = QuerySpec.model_json_schema()
    raw, changes = canonicalize_multi(raw)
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
                    if node.get('title') == 'Reduction':
                        raise ValueError('Unknown reduction field: '+key)
                    changes.append(path+'.'+key+':drop_unknown'); continue
                # Nullable schema defaults must still validate as the original type.
                prop = props[key]
                nullable = any(v.get('type') == 'null' for v in prop.get('anyOf', []))
                if item is None and key not in node.get('required', []) and not nullable:
                    changes.append(path+'.'+key+':default'); continue
                output[key] = clean(item, prop, path+'.'+key)
            if node.get('title') == 'PeriodSpec':
                kind = output.get('kind'); date = output.get('date')
                end = output.get('end')
                if kind == 'date_range' and isinstance(end,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',end):
                    year, month, day = map(int,end.split('-'))
                    if 1 <= year <= 9999 and 1 <= month <= 12:
                        last = calendar.monthrange(year,month)[1]
                        if last < day <= 31:
                            output['end'] = f'{year:04}-{month:02}-{last:02}'
                            changes.append(path+'.end:month_end_clamped')
                # These bounds are unused by the period resolver. A model often
                # supplies every schema field, including an impossible month end.
                # Drop only redundant bounds; explicit date_range bounds still
                # validate strictly instead of silently shifting the query.
                if kind != 'date_range':
                    for bound in ('start', 'end'):
                        if isinstance(output.get(bound),str):
                            from datetime import date as Date
                            try: Date.fromisoformat(output[bound])
                            except ValueError:
                                output.pop(bound)
                                changes.append(path+'.'+bound+':invalid_redundant_bound')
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
    if not isinstance(output, dict): raise ValueError('QuerySpec must be an object')
    for key in ('filters','entities'):
        items = []
        for item in output.get(key) or []:
            if item.get('dim') in ('period','shop'):
                changes.append('spec.'+key+':drop_context_dim'); continue
            old = item.get('dim'); item['dim'] = DIM_ALIASES.get(old, old)
            if item['dim'] != old: changes.append('spec.'+key+':dim_alias')
            if key == 'filters':
                op = item.get('op','eq')
                vals = item.get('values')
                if op not in ('in','not_in') and vals is not None:
                    if len(vals) != 1: raise ValueError('Scalar filter requires one value')
                    item['value'] = vals[0]; item.pop('values',None)
                    changes.append('spec.filters:scalar_value')
                value = item.get('values') if item.get('values') is not None else item.get('value')
                if op in ('in','not_in') and (not isinstance(value,list) or any(isinstance(v,(dict,list)) for v in value)):
                    raise ValueError('Membership filter requires scalar values')
                if op not in ('in','not_in') and isinstance(value,(dict,list)):
                    raise ValueError('Comparison filter requires a scalar')
                if item['dim'].startswith('is_'):
                    def boolean(v):
                        return {'true':True,'false':False}.get(v.casefold(),v) if isinstance(v,str) else v
                    if 'value' in item: item['value'] = boolean(item['value'])
                    if item.get('values') is not None: item['values'] = [boolean(v) for v in item['values']]
            items.append(item)
        output[key] = items
    output['group_by'] = [DIM_ALIASES.get(d,d) for d in output.get('group_by') or []]
    from .measures import REGISTRY
    measure = REGISTRY.get(output.get('measure'))
    # Use registry shape only when the model omitted the output contract.
    if measure and measure.name == 'most_popular_item':
        limit = (output.get('params') or {}).get('limit')
        if isinstance(limit, int) and not isinstance(limit, bool) and limit >= 1 and not output.get('rank'):
            output['rank'] = {'k': limit}
            output['params'].pop('limit')
            changes.append('spec.rank:explicit_limit')
    if measure and not output.get('output') and not output.get('reduction'):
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
    raw = sample_json(row)
    repaired, changes = repair_spec(raw)
    return QuerySpec.model_validate(repaired), changes
