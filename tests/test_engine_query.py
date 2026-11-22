import json
import tempfile
import unittest
from pathlib import Path
from datetime import date as D
import pandas as pd
from engine import Shop, QuerySpec, execute, Result, Unanswerable, Abstain, Ambiguous, EntityResolver
from engine.catalog import render_catalog
from engine.query import format_value
from engine.measures import REGISTRY
from test_engine_measures import fixture


class QueryTests(unittest.TestCase):
    def setUp(self): self.shop=Shop(fixture(),as_of='2024-03-10')
    def q(self,measure='revenue',**kw):
        spec=dict(measure=measure,period={'kind':'this_month'});spec.update(kw)
        return execute(self.shop,spec)
    def answer(self,expected,measure='revenue',**kw):
        r=self.q(measure,**kw);self.assertIsInstance(r,Result,str(r));self.assertEqual(r.value,expected);return r
    def test_scalar_and_format(self):
        r=self.answer(550);self.assertEqual(r.to_dict(),{'type':'number','answer':550})
        self.assertEqual(r.evidence['as_of'],'2024-03-10')
        self.answer(12.5,'cancel_rate',output={'type':'percent'})
        self.answer('2024-03-02','busiest_day',output={'type':'date'})
        r=self.answer('2024-03','busiest_day',output={'type':'date_month'});self.assertEqual(r.to_dict()['type'],'date')
        self.answer('Chị Ánh','loyal_customer',output={'type':'string'})
        self.answer('Thuốc (M)','most_popular_item',output={'type':'string'})
        self.answer('L1','nearest_expiry_lot',output={'type':'string'})
        self.answer('2024-03-10','nearest_expiry_lot',output={'type':'date'})
        self.assertEqual(format_value(1.005,'percent','percent'),1.01)
        self.assertEqual(format_value(2.5,'number','money'),3)
    def test_group_rank_and_table(self):
        self.answer(['Thuốc (M)','B (l)'],'qty_sold_base',group_by=['product'],rank={'k':2},output={'type':'list'})
        self.answer('Chị Ánh',group_by=['customer'],rank={'k':1},output={'type':'string'})
        self.answer({'columns':['customer','revenue','order_count'],'rows':[['Chị Ánh',280,3],['Bình',180,2]]},group_by=['customer'],output={'type':'table','columns':['customer','revenue','order_count']})
        self.answer(['B (l)'],'qty_sold_base',group_by=['product'],rank={'order':'asc','k':1},output={'type':'list'})
        self.answer(['X'],'supplier_ranking_money',group_by=['supplier'],rank={'k':1},output={'type':'list'})
        self.answer(['Chị Ánh'],group_by=['customer'],threshold={'comparator':'gt','value':180},output={'type':'list'})
        self.assertIsInstance(self.q(group_by=['customer']),Abstain)
    def test_filters_and_entities(self):
        self.answer(280,filters=[{'dim':'customer','value':'C1'}])
        self.answer(90,filters=[{'dim':'product','op':'in','values':['B']}])
        self.answer(450,entities=[{'dim':'product','text':'thuoc (m)'}])
        resolver=EntityResolver(self.shop)
        self.assertEqual(resolver.resolve('customer','chi anh').code,'C1')
        self.assertEqual(resolver.resolve('category','Thuốc').code,'Thuốc')
        self.assertEqual(resolver.resolve('ingredient','A + B').code,'A + B')
        self.assertEqual(resolver.resolve('staff','Lan').code,'S1')
        self.assertEqual(resolver.resolve('supplier','X').code,'X')
        self.assertIsInstance(self.q(entities=[{'dim':'product','text':'zzzzzzzz'}]),Ambiguous)
        t=fixture();t['products'].append(dict(t['products'][0],product_id='A2'))
        with self.assertRaises(Ambiguous) as ctx: EntityResolver(Shop(t,as_of='2024-03-10')).resolve('product','Thuốc (M)')
        self.assertEqual({c.code for c in ctx.exception.candidates[:2]},{'A','A2'})
    def test_comparisons_and_thresholds(self):
        self.answer(550,compare_op='diff')
        self.answer(511.11,compare_op='pct_change',compare_period={'kind':'date_range','start':'2024-02-01','end':'2024-02-29'},output={'type':'percent'})
        self.answer(6.11,compare_op='ratio',compare_period={'kind':'date_range','start':'2024-02-01','end':'2024-02-29'})
        self.answer(50.91,compare_op='share_of_total',filters=[{'dim':'customer','value':'C1'}],output={'type':'percent'})
        self.answer(10,period={'kind':'day','date':'2024-03-01'},compare_period={'kind':'day','date':'2024-02-28'},compare_op='diff')
        self.answer(True,threshold={'comparator':'ge','value':550},output={'type':'boolean'})
        self.answer(False,threshold={'comparator':'gt','value':550},output={'type':'boolean'})
        self.assertIsInstance(self.q(period={'kind':'day','date':'2024-03-10'},compare_period={'kind':'day','date':'2024-03-09'},compare_op='ratio'),Unanswerable)
    def test_filter_only_and_expiry_lists(self):
        self.answer(['B (l)'],'out_of_stock_items',output={'type':'list'})
        self.answer(['Thuốc (M)'],'expiring_lots',params={'n':10},output={'type':'list'})
        self.answer([1,23],'stock_in_big_units',filters=[{'dim':'product','value':'A'}],output={'type':'list'})
        self.answer({'columns':['name','qty_base'],'rows':[['B (l)',0]]},'out_of_stock_items',output={'type':'table'})
    def test_unknown_missing_coverage(self):
        self.assertIsInstance(self.q('unknown'),Unanswerable)
        self.assertIsInstance(self.q(period={'kind':'day','date':'2020-01-01'}),Unanswerable)
        self.assertIsInstance(self.q(filters=[{'dim':'absent','value':'x'}]),Unanswerable)
        t=fixture();t.pop('expenses');self.shop=Shop(t,as_of='2024-03-10')
        self.assertIsInstance(self.q('net_profit'),Unanswerable)
        self.assertIsInstance(self.q('other_tables',params={'table':'other_missing','aggregation':'count'}),Unanswerable)
    def test_load_manifest_and_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            tables={k:pd.DataFrame(v) for k,v in fixture().items()}
            manifest={'tables':{},'json_columns':{'products':['aliases']}}
            tables['products']['aliases']=['["Alias"]','[]','[]']
            for key,table in tables.items():
                filename=key+'.pkl';table.to_pickle(root/filename);manifest['tables'][key]=filename
            (root/'manifest.json').write_text(json.dumps(manifest))
            loaded=Shop.load(root,as_of='2024-03-10')
            self.assertEqual(loaded.tables['products'][0]['aliases'],['Alias'])
            self.assertEqual(execute(loaded,{'measure':'revenue','period':{'kind':'this_month'}}).value,550)
            manifest['tables']={'orders':'orders.pkl'};manifest['json_columns']={}
            tables['orders'].to_pickle(root/'orders.pkl');(root/'manifest.json').write_text(json.dumps(manifest))
            self.assertEqual(len(Shop.load(root,as_of='2024-03-10').tables['orders']),10)
        text=render_catalog()
        for name in REGISTRY: self.assertIn(name+'|',text)
        self.assertIn('tet',text);self.assertIn('active_ingredient',text)
        self.assertNotIn('net_profit|',render_catalog(Shop({'orders':fixture()['orders']},as_of='2024-03-10')))
    def test_every_registered_measure_has_explicit_test(self):
        source=(Path(__file__).parent/'test_engine_measures.py').read_text()
        for name,m in REGISTRY.items():
            self.assertIn("'"+name+"'",source,name)
            self.assertTrue(m.description_vi);self.assertTrue(m.output_kind);self.assertTrue(m.default_aggregation)

class QueryEdgeCaseTests(unittest.TestCase):
    setUp = QueryTests.setUp
    q = QueryTests.q
    answer = QueryTests.answer
    def test_order_group_without_lines(self):
        t=fixture();t.pop('lines');self.shop=Shop(t,as_of='2024-03-10')
        self.answer({'columns':['customer','order_count'],'rows':[['Chị Ánh',3],['Bình',2]]},'order_count',group_by=['customer'],output={'type':'table'})
    def test_debt_group_and_age_filters(self):
        self.answer(['Chị Ánh'],'debt_outstanding_at',group_by=['customer'],filters=[dict(dim='debt_age',op='gt',value=9)],output={'type':'list'})
    def test_grouped_expiry_and_filter_collections(self):
        self.answer(['Thuốc (M)'],'expiring_lots',group_by=['product'],params={'n':10},output={'type':'list'})
        self.answer(['B (l)'],'out_of_stock_items',group_by=['product'],output={'type':'list'})
    def test_tied_rank_uses_code(self):
        t=fixture();t['orders'][2]['staff_id']='S0';t['orders'][2]['staff_name']='Zero'
        self.shop=Shop(t,as_of='2024-03-10')
        self.answer(['Zero','Mai'],'revenue',period={'kind':'date_range','start':'2024-03-02','end':'2024-03-04'},group_by=['staff_id'],rank={'order':'asc'},output={'type':'list'},filters=[{'dim':'staff_id','op':'in','values':['S0','S2']}])
    def test_bad_output_shape_abstains(self):
        self.assertIsInstance(self.q(output={'type':'boolean'}),Abstain)
        self.assertIsInstance(self.q(output={'type':'string'}),Abstain)
        self.assertIsInstance(self.q(output={'type':'list'}),Abstain)


if __name__ == '__main__':
    unittest.main()
