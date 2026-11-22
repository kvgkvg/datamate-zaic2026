"""Regression proof for flat exports and nonfatal source/conversion errors."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from canon.builder import build, save_tables, load_tables
from canon.profile import Profile, Conversion, Column, upgrade_sales
from canon.profiler import prepare_stage, collect_stage
from canon.schema import fields_for
from canon.validate import validate
from llm.batch import write_jsonl
from scripts.common import read_jsonl


def fixture(role='sales'):
    fields = dict(ID='order_id', Item='product_name', Qty='qty', Date='order_date',
                  State='status', Buyer='customer_name')
    return Profile.model_validate(dict(shop='synthetic', tables=[dict(name='flat', role=role, sources=[dict(name='flat')])],
        mappings={'flat': dict(columns={'flat': {c:dict(field=f, description=c) for c,f in fields.items()}})},
        rules={'flat':dict(fill_down=['order_id','order_date'],value_maps={'status':{'done':'completed'}})},
        units=dict(quantities_are_base=True))), pd.DataFrame([
            ['A','p',1,'01/01/2026','done','one'], ['', 'q',2,'','done','one'],
            ['A','r',3,'01/01/2026','cancelled','two'], ['B','s',1,'02/01/2026','done','three']], columns=list(fields))


class SalesTests(unittest.TestCase):
    def test_flat_union_fill_mode_and_roundtrip(self):
        p, frame = fixture()
        tables, d = build(p, {'flat':frame})
        self.assertEqual(len(tables['orders']),2)
        self.assertEqual(len(tables['lines']),4)
        self.assertEqual(tables['orders']['status'].tolist(), ['completed','completed'])
        self.assertEqual(tables['orders']['customer_name'].tolist(), ['one','three'])
        self.assertEqual(d['order_conflicts'],2)
        self.assertEqual(tables['lines']['order_id'].tolist(), ['A','A','A','B'])
        # Diagnostic examples may contain numpy scalars and dates.
        d['warnings'].append(dict(date=pd.Timestamp('2026-01-01'), count=np.int64(2)))
        with tempfile.TemporaryDirectory() as temp:
            save_tables(tables,d,p,temp)
            loaded, diagnostics = load_tables(temp)
            self.assertEqual(len(loaded['orders']),2)
            self.assertEqual(diagnostics['warnings'][-1]['count'],2)
        self.assertIn('status',fields_for('lines'))
        self.assertIn('unit_price',fields_for('sales'))

    def test_explicit_orders_fill_gaps_keep_authority(self):
        p, frame = fixture('lines')
        p.tables.append(type(p.tables[0])(name='headers',role='orders',sources=[dict(name='heads')]))
        p.mappings['headers'] = type(p.mappings['flat'])(columns={'heads':dict(ID=dict(field='order_id',description=''), State=dict(field='status',description=''))})
        tables,d = build(p,dict(flat=frame,heads=pd.DataFrame([['A',None],['B','delivering']],columns=['ID','State'])))
        self.assertEqual(tables['orders']['status'].tolist(),['completed','delivering'])
        self.assertEqual(tables['orders']['customer_name'].tolist(),['one','three'])

    def test_bad_table_and_mixed_metrics_do_not_abort(self):
        p,frame=fixture()
        p.tables.insert(0,type(p.tables[0])(name='bad',role='orders',sources=[dict(name='missing')]))
        tables,d=build(p,{'flat':frame})
        self.assertTrue(any(w['kind']=='skipped_table' for w in d['warnings']))
        d['parse'].append(dict(table='flat',source='flat',demoted_mappings=[['x','invalid']]))
        validate(p,tables,d)
        p.tables=p.tables[:1]
        with self.assertRaisesRegex(ValueError,'No sales data at all'):
            build(p,{})

    def test_units_priorities_missing_parent_invalid_cycles(self):
        p,frame=fixture()
        p.units.chained=True
        p.units.conversions=[Conversion(product='p',unit='box',factor_to_base=3),
                             Conversion(product='p',unit='bag',factor_to_base=2,parent_unit='missing')]
        # Validate assignments using the contract.
        p=Profile.model_validate(p.model_dump())
        p.tables.append(type(p.tables[0])(name='units',role='unit_conversions',sources=[dict(name='units')]))
        p.mappings['units']=type(p.mappings['flat'])(columns={'units':{c:dict(field=c,description=c) for c in ['product','unit','factor_to_base','parent_unit']}})
        p.units.table='units'
        raw=pd.DataFrame([['p','box',10,None],['p','box',20,None],['p','box',20,None],
                          [None,'plate',1,None],['p','zero',0,None],['p','loop',1,'loop']],columns=['product','unit','factor_to_base','parent_unit'])
        from canon.builder import _conversion_factors
        tables,d=build(p,{'flat':frame,'units':raw})
        factors=_conversion_factors(p,tables)
        self.assertEqual(factors[('p','box')],20)
        self.assertNotIn(('p','bag'),factors)
        self.assertNotIn(('p','loop'),factors)
        self.assertGreaterEqual(len(d['warnings']),5)

    def test_affected_preparation_and_collect_merge(self):
        p,frame=fixture('lines')
        self.assertEqual(upgrade_sales(p),['flat'])
        self.assertEqual(upgrade_sales(p),[])
        p.tables.append(type(p.tables[0])(name='optional',role='other:kept',sources=[dict(name='aux')]))
        inv=dict(readme='synthetic',sources=[dict(name='flat',columns=list(frame),n_rows=4,column_stats={
            c:dict(guessed_kind='text',n_distinct=frame[c].nunique(),examples=frame[c].tolist(),top15=[]) for c in frame})])
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            path=prepare_stage('B',{'synthetic':inv},{'synthetic':p},folder/'B',only_affected=True)
            requests=read_jsonl(path)
            self.assertEqual(len(requests),2)
            answers=[dict(id=k,choices=[p.mappings['flat'].model_dump_json()]*r['n']) for k,r in requests.items()]
            write_jsonl(folder/'B/responses.jsonl',answers)
            updated=collect_stage(path,folder/'B/responses.jsonl',{'synthetic':p},{'synthetic':inv})['synthetic']
            self.assertEqual(len(updated.tables),2)
            self.assertEqual(updated.affected_b,[])
            self.assertEqual(updated.affected_c,['flat'])
            self.assertEqual(p.affected_b,['flat'])
            cpath=prepare_stage('C',{'synthetic':inv},{'synthetic':updated},folder/'C',frames={'synthetic':{'flat':frame}},only_affected=True)
            crequests=read_jsonl(cpath)
            self.assertEqual(len(crequests),2)
            self.assertEqual({json.loads(k)[1] for k in crequests},{'C'})
            write_jsonl(folder/'C/responses.jsonl',[dict(id=k,choices=[json.dumps(dict(rules={'flat':updated.rules['flat'].model_dump()}))]*r['n']) for k,r in crequests.items()])
            done=collect_stage(cpath,folder/'C/responses.jsonl',{'synthetic':updated},{'synthetic':inv})['synthetic']
            self.assertEqual(done.affected_c,[])
            self.assertEqual(upgrade_sales(done),[])
            self.assertEqual(done.affected_b,[])
            updated.mappings['flat'].columns['flat']['Buyer'].field = 'extra'
            with self.assertRaisesRegex(ValueError, 'Mapping changed'):
                collect_stage(cpath,folder/'C/responses.jsonl',{'synthetic':updated},{'synthetic':inv})

    def test_existing_order_fields_with_extra_status_map_requeue(self):
        p,_=fixture('lines')
        p.mappings['flat'].columns['flat']['State']=Column(field='extra',description='')
        p.rules['flat'].value_maps={'x_state':{'done':'completed'}}
        p.tables.append(type(p.tables[0])(name='heads',role='orders',sources=[dict(name='heads')]))
        p.mappings['heads']=p.mappings['flat'].model_copy(deep=True)
        self.assertEqual(upgrade_sales(p),[])
        self.assertEqual(p.affected_b,['flat'])
        self.assertEqual(p.affected_c,['flat'])

    def test_bad_source_can_be_skipped_by_build_reader(self):
        from scripts.inventory import read_shop
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/'good.csv').write_text('ID,Qty\nA,1\n')
            (root/'bad.xlsx').write_text('invalid workbook')
            errors=[]
            frames=read_shop(root,errors=errors)
            self.assertEqual(set(frames),{'good.csv'})
            self.assertEqual(errors[0]['kind'],'skipped_source')
            with self.assertRaises(RuntimeError):
                read_shop(root)

if __name__=='__main__':
    unittest.main()
