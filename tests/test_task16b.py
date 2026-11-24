"""Synthetic regressions for malformed Stage F outputs; no production fixtures."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from canon.convention_io import collect_sample, column_inventory, request_schema
from canon.conventions import validate_references
from canon.profile import Conventions, Profile
from canon.profiler import collect_stage as real_collect_stage, requests_for
from unittest.mock import patch
from llm.batch import prepare, write_jsonl


def collect_stage(requests, responses, profiles, inventories):
    """Voting tests isolate gates; test_task16c exercises real gate integration."""
    inventories = {s:dict(readme='Ticket ID Item Money Job names',split='train',sources=[]) for s in profiles}
    with patch('canon.evidence.verify_span'), patch('canon.evidence.data_reason',return_value='synthetic gate'), patch('canon.evidence.mapped_frames',return_value={}), patch('canon.profiler.read_shop',return_value={}):
        return real_collect_stage(requests,responses,profiles,inventories)


def profile():
    return Profile.model_validate(dict(shop='synthetic', tables=[dict(name='sales', role='sales', sources=[dict(name='export')])],
        mappings={'sales': dict(columns={'export': {
            'Ticket': dict(field='order_id', description='Ticket ID'),
            'Item': dict(field='product_name', description='Item'),
            'Money': dict(field='line_amount', description='Money'),
            'Tasks': dict(field='extra', description='Job names')}})}))


def context(p):
    from canon.builder import extra_names
    return dict(readme='Explicit conventions only.', tables=[t.model_dump() for t in p.tables],
        mappings={k:v.model_dump() for k,v in p.mappings.items()},
        extra_names={'sales':extra_names(['Ticket','Item','Money','Tasks'])})


def wire():
    result = dict(grain=[dict(table='sales', column='line_amount', grain='order', key_columns=['order_id'], revenue=True)],
        row_kinds=[dict(table='sales', kind='fee', patterns=[dict(column='product_name', pattern='^Shipping$')],
                        inherit_key=['order_id'], inherit_fields=['line_amount'])],
        alias_tables=[], multi_value_columns=[dict(table='sales',column='x_tasks',separator=';',meaning='jobs',amount_allocation='unspecified')],
        composite_columns=[dict(table='sales',column='product_name',pattern=r'^(.+) / (.+)$',components=['base','size'])],
        adjustment_links=[])
    for entries in result.values():
        for entry in entries: entry['evidence'] = 'Ticket ID Item Money Job names'
    return result


def schema_accepts(value, schema, root=None):
    """Small dependency-free checker for the schema vocabulary emitted here."""
    root = schema if root is None else root
    if '$ref' in schema:
        return schema_accepts(value,root['$defs'][schema['$ref'].rsplit('/',1)[1]],root)
    if 'anyOf' in schema:
        return any(schema_accepts(value, option,root) for option in schema['anyOf'])
    kind = schema['type']
    if kind == 'object':
        return (isinstance(value, dict) and set(schema['required']) <= set(value)
                and set(value) <= set(schema['properties'])
                and all(schema_accepts(v, schema['properties'][k],root) for k,v in value.items()))
    if kind == 'array':
        return (isinstance(value, list) and schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', float('inf'))
                and (not schema.get('uniqueItems') or len({json.dumps(v,sort_keys=True) for v in value}) == len(value))
                and all(schema_accepts(v,schema['items'],root) for v in value))
    if kind == 'null': return value is None
    if kind == 'boolean': return isinstance(value,bool)
    if kind == 'string':
        return isinstance(value,str) and len(value) >= schema.get('minLength',0) and ('enum' not in schema or value in schema['enum'])
    raise AssertionError(kind)


class StageFTests(unittest.TestCase):
    def test_schema_roundtrip_all_sections_and_transport(self):
        p=profile(); c=context(p); data=wire(); schema=request_schema(c)
        self.assertTrue(schema_accepts(data,schema))
        result,rejected=collect_sample(data,p)
        self.assertEqual(rejected,[])
        self.assertEqual(result['grain']['sales']['line_amount']['key'],['order_id'])
        self.assertEqual(result['row_kinds']['sales'][0]['patterns'],{'product_name':'^Shipping$'})
        # Exercise nonempty cross-table sections too (self join is sufficient).
        data['alias_tables']=[dict(table='sales',alias_column='product_name',canonical_column='product_name',
            evidence='Item',target_table='sales',join_column='product_name',category_column=None,target_category_column='category')]
        data['adjustment_links']=[dict(table='sales',key=['order_id'],amount_column='line_amount',target_table='sales',
            evidence='Ticket ID Money',target_key=['order_id'],target_column='line_amount',already_net=True,operation='subtract')]
        self.assertTrue(schema_accepts(data,schema))
        self.assertFalse(collect_sample(data,p)[1])
        requests=list(requests_for('synthetic','F','',c))
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'requests.jsonl';write_jsonl(path,requests); folder=prepare(path)
            batched=[json.loads(s) for s in (folder/'requests.jsonl').read_text().splitlines()]
            for row in batched:
                self.assertEqual(row['extra']['structured_outputs']['json'],schema)
                self.assertFalse(row['extra']['chat_template_kwargs']['enable_thinking'])
                self.assertEqual(row['max_tokens'],4096)
        # Other profiler stages retain their existing generation settings.
        other=next(requests_for('synthetic','E','',{}))
        self.assertTrue(other['extra']['chat_template_kwargs']['enable_thinking'])
        self.assertEqual(other['max_tokens'],8192)

    def test_schema_rejects_raw_and_unmapped_columns_and_nested_shapes(self):
        schema=request_schema(context(profile()))
        for column in ['Money','payable_total','x_money']:
            data=wire();data['grain'][0]['column']=column
            self.assertFalse(schema_accepts(data,schema))
        data=wire();data['grain'][0]['key_columns']=['Ticket']
        self.assertFalse(schema_accepts(data,schema))
        data=wire();data['composite_columns'][0]['pattern']={'pattern':'(.*)','components':['part']}
        self.assertFalse(schema_accepts(data,schema))
        data=wire();data['grain'][0]['key_columns']=[]
        self.assertFalse(schema_accepts(data,schema))
        data=wire();data['row_kinds'][0]['inherit_key']=[]
        self.assertFalse(schema_accepts(data,schema))
        self.assertEqual(column_inventory(context(profile()))['sales'],['line_amount','order_id','product_name','x_tasks'])

    def test_observed_nested_maps_and_mixed_keys_salvage_valid_neighbors(self):
        data=dict(grain={'sales':{
            'grain':dict(grain='line',key=['order_id'],revenue=False),
            'line_amount':dict(grain='order',key=['order_id','Ticket'])}},
            composite_columns={'sales':{'pattern':dict(pattern='(.+)',components=['part'])}},
            row_kinds={'sales':[dict(kind='goods',patterns={'^$':''}),
                                dict(kind='fee',patterns={'product_name':'^Shipping$'})]},
            multi_value_columns={'sales':{'x_tasks':dict(separator=';',meaning='jobs')}})
        result,rejected=collect_sample(data,profile())
        self.assertFalse(result['grain'])
        self.assertFalse(result['composite_columns'])
        self.assertEqual(len(result['row_kinds']['sales']),1)
        self.assertTrue(result['multi_value_columns'])
        self.assertEqual(len(rejected),4)

    def test_generic_degenerate_regex_rejection_and_missing_cell(self):
        for pattern in ['', '.*', '^.*$', '.+', '^', 'a*', r'[\s\S]*']:
            with self.subTest(pattern=pattern), self.assertRaises(ValueError):
                validate_references(profile(),Conventions(row_kinds={'sales':[dict(kind='fee',patterns={'product_name':pattern})]}))
        for pattern in ['^$', '^Shipping$', r'^NOTE\b']:
            validate_references(profile(),Conventions(row_kinds={'sales':[dict(kind='fee',patterns={'product_name':pattern})]}))

    def test_each_section_salvages_individual_entries(self):
        data=wire()
        data['grain'].append(dict(table='sales',column='product_name',grain='order',key_columns=[]))
        data['row_kinds'].append(dict(table='sales',kind='goods',patterns=[dict(column='product_name',pattern='.*')],inherit_key=[],inherit_fields=[]))
        data['multi_value_columns'].append(dict(table='sales',column='Money',separator=';',meaning='jobs'))
        data['composite_columns'].append(dict(table='sales',column='x_tasks',pattern='(.+)',components=['one','two']))
        data['alias_tables']=[dict(table='sales',alias_column='product_name',canonical_column='product_name',target_table='missing',join_column='product_name')]
        data['adjustment_links']=[dict(table='sales',key=['order_id'],amount_column='line_amount',target_table='sales',target_key=['order_id','product_name'],target_column='line_amount',already_net=True)]
        result,rejected=collect_sample(data,profile())
        self.assertEqual(len(rejected),6)
        self.assertTrue(result['grain']); self.assertTrue(result['row_kinds'])
        self.assertTrue(result['multi_value_columns']); self.assertTrue(result['composite_columns'])
        self.assertFalse(result['alias_tables']); self.assertFalse(result['adjustment_links'])

    def test_zero_valid_and_missing_requests_fall_back_without_mutating_inputs(self):
        p=profile();p.conventions=Conventions(grain={'sales':{'line_amount':dict(grain='line')}})
        requests=list(requests_for('synthetic','F','',context(p)))
        for responses in [[],[dict(id=r['id'],choices=['broken JSON']*r['n']) for r in requests],
                          [dict(id=r['id'],choices=[json.dumps({'grain':{'sales':{'grain':{'grain':'line'}}}})]*r['n']) for r in requests]]:
            with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as log:
                root=Path(d);write_jsonl(root/'requests.jsonl',requests);write_jsonl(root/'responses.jsonl',responses)
                updated=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':p},{})
                self.assertEqual(updated['synthetic'].conventions,Conventions())
                self.assertIn('warning',log.getvalue())
                self.assertEqual(updated['synthetic'].confidence['F/""/@unparseable'],4)
                self.assertTrue(p.conventions.grain)

    def test_partial_collection_and_stale_mapping_guard(self):
        p=profile();requests=list(requests_for('synthetic','F','',context(p)))
        data=wire(); data['row_kinds'][0]['patterns']=[dict(column='product_name',pattern='.*')]
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            root=Path(d);write_jsonl(root/'requests.jsonl',requests)
            write_jsonl(root/'responses.jsonl',[dict(id=r['id'],choices=[json.dumps(data)]*r['n']) for r in requests])
            updated=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':p},{})
            self.assertTrue(updated['synthetic'].conventions.grain)
            self.assertFalse(updated['synthetic'].conventions.row_kinds)
            self.assertFalse(p.conventions.grain)
            p.mappings['sales'].columns['export']['Money'].field='unit_price'
            with self.assertRaisesRegex(ValueError,'Mappings changed'):
                collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':p},{})

    def test_explicit_empty_is_valid_and_malformed_identity_is_isolated(self):
        self.assertEqual(collect_sample({s:[] for s in Conventions.model_fields},profile())[0],Conventions().model_dump())
        data=wire();data['grain'].append(dict(table=['bad'],column='line_amount',grain='line'))
        result,rejected=collect_sample(data,profile())
        self.assertTrue(result['grain']);self.assertEqual(len(rejected),1)

    def test_invalid_sections_do_not_vote_against_valid_sections(self):
        p=profile();requests=list(requests_for('synthetic','F','',context(p)))
        good_grain=wire()
        good_grain['multi_value_columns']=[dict(table='sales',column='Money',separator=';',meaning='jobs')]
        good_multi=wire()
        good_multi['grain']=[dict(table='sales',column='Money',grain='line',key_columns=[],revenue=False)]
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            root=Path(d);write_jsonl(root/'requests.jsonl',requests)
            write_jsonl(root/'responses.jsonl',[
                dict(id=requests[0]['id'],choices=[json.dumps(good_grain)]*3),
                dict(id=requests[1]['id'],choices=[json.dumps(good_multi)])])
            updated=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':p},{})
            self.assertTrue(updated['synthetic'].conventions.grain)
            self.assertTrue(updated['synthetic'].conventions.multi_value_columns)

    def test_invalid_leaf_vote_uses_valid_section_fallback(self):
        p=profile();requests=list(requests_for('synthetic','F','',context(p)))
        # All four entries are valid individually. The leaf vote would combine
        # order grain (2 votes, last wins tie) with empty keys (2 votes).
        choices=[]
        for grain,key in [('order',['order_id']),('line',[]),('line',[]),('order',['product_name'])]:
            choices.append(json.dumps(dict(grain={'sales':{'line_amount':dict(grain=grain,key=key)}})))
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            root=Path(d);write_jsonl(root/'requests.jsonl',requests)
            write_jsonl(root/'responses.jsonl',[dict(id=requests[0]['id'],choices=choices[:3]),
                                               dict(id=requests[1]['id'],choices=choices[3:])])
            updated=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':p},{})
            result=updated['synthetic']
            validate_references(result,result.conventions)
            self.assertEqual(result.conventions.grain['sales']['line_amount'].key,['product_name'])
            self.assertEqual(result.confidence['F/""/grain/@vote_fallback'],1)
