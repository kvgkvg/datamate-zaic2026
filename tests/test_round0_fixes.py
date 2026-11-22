"""Round-0 regressions on synthetic data only; no reference answers or network."""
import json
import os
import time
import unittest

from engine import Shop, execute, Result, Abstain, Unanswerable
from engine.repair import parse_sample, repair_spec, required_nullable_schema
from engine.query import QuerySpec
from pipeline.prompt import summarize, request_schema, build_messages
from pipeline.vote import vote, decide
from pipeline.execution import isolated_shop


def isolated_test_worker(connection, task):
    connection.send(None)
    while True:
        row = connection.recv()
        if row['id'] == 'hang': time.sleep(60)
        if row['id'] == 'crash': os._exit(1)
        if row['id'] == 'partial':
            os.write(connection.fileno(), b'\x00\x00\x00\x20x')
            time.sleep(60)
        connection.send(dict(id=row['id'], result={'type':'number','answer':1}))


class Round0Tests(unittest.TestCase):
    def shop(self):
        return Shop(dict(orders=[
            dict(order_id='a',order_date='2026-05-01',status='completed',customer_id='C'),
            dict(order_id='b',order_date='2026-05-01',status='cancelled',customer_id='C'),
            dict(order_id='c',order_date='2026-05-02',status='returned'),
            dict(order_id='d',order_date='2026-05-03',status='delivering')],
            lines=[dict(order_id='a',product_name='Gạo',unit='kg',qty=2,qty_base=2,line_amount=20,unit_price=10),
                   dict(order_id='b',product_name='Gạo',unit='kg',qty=2,qty_base=2,line_amount=20,unit_price=10),
                   dict(order_id='c',product_name='Gạo',unit='kg',qty=2,qty_base=2,line_amount=20,unit_price=10),
                   dict(order_id='d',product_name='Đậu',unit='kg',qty=3,qty_base=3,line_amount=15,unit_price=5)]),
            as_of='2026-05-03')

    def run_spec(self, measure, **kwargs):
        return execute(self.shop(),dict(measure=measure,period={'kind':'this_month'},**kwargs))

    def test_schema_requires_all_properties_and_preserves_enums(self):
        schema = request_schema(summarize(self.shop()))
        def visit(node):
            if isinstance(node, dict):
                if 'properties' in node:
                    self.assertEqual(set(node['required']),set(node['properties']))
                for value in node.values(): visit(value)
            elif isinstance(node, list):
                for value in node: visit(value)
        visit(schema)
        self.assertIn('month',schema['$defs']['PeriodSpec']['properties']['kind']['enum'])
        self.assertEqual(schema['$defs']['Rank']['properties']['by']['anyOf'][1],{'type':'null'})
        self.assertNotIn('required',QuerySpec.model_json_schema()['$defs']['Output'])
        self.assertEqual(required_nullable_schema(schema),schema)

    def test_repairs_old_errors_unknown_keys_and_nullable_defaults(self):
        raw=dict(measure='revenue',period=dict(kind='month',date='2026-05',unknown='drop'),
                 filters=None,params={'arbitrary':{'preserved':True}},unknown=1)
        spec, changes=parse_sample(dict(content=json.dumps(raw),error='old validation error'))
        self.assertEqual((spec.period.month,spec.period.year),(5,2026))
        self.assertEqual(spec.filters,[])
        self.assertEqual(spec.params,raw['params'])
        self.assertTrue(any('drop_unknown' in c for c in changes))
        self.assertEqual(repair_spec(spec.model_dump(mode='json'))[1],[])
        nullable = dict(measure='most_popular_item',period={'kind':'this_month'},
                        rank={'order':'desc','k':None,'by':None},output=None)
        self.assertEqual(parse_sample({'spec':nullable})[0].output.type,'string')
        dated = dict(measure='revenue',period={'kind':'month','date':'2026-05-01'})
        repaired, _ = parse_sample({'spec':dated})
        self.assertEqual(repair_spec(repaired.model_dump(mode='json'))[1],[])
        with self.assertRaises(ValueError): parse_sample(dict(spec=dict(measure='revenue',period={'kind':'month'})))

    def test_output_defaults_and_entity_parameters(self):
        self.assertEqual(self.run_spec('cancel_rate').to_dict(),{'type':'percent','answer':25.0})
        self.assertEqual(self.run_spec('busiest_day').to_dict(),{'type':'date','answer':'2026-05-01'})
        self.assertEqual(self.run_spec('most_popular_item').to_dict(),{'type':'string','answer':'Gạo'})
        self.assertEqual(self.run_spec('price_on',params={'product_name':'Gạo'}).value,10)
        self.assertEqual(self.run_spec('qty_sold_base',params={'product':'Gạo','unit':'kg'}).value,2)
        self.assertEqual(self.run_spec('avg_order_value').value,18)
        self.assertEqual(self.run_spec('distinct_customers').value,1)
        self.assertEqual(self.run_spec('revenue').value,35)
        self.assertIsInstance(self.run_spec('revenue',params={'shop':'anything'}),Abstain)
        self.assertIsInstance(self.run_spec('revenue',params={'table':{'rows':[['fabricated',1]]}}),Abstain)
        self.assertIsInstance(self.run_spec('revenue',params={'compare_to':{'kind':'last_month'}}),Abstain)
        self.assertIsInstance(self.run_spec('other_tables',params={'query':'SELECT arbitrary SQL'}),Abstain)

    def test_collections_tables_date_ranking_and_price_event(self):
        result = self.run_spec('most_popular_item',params={'limit':2})
        self.assertEqual(result.to_dict(),{'type':'list','answer':['Gạo','Đậu']})
        result = self.run_spec('revenue',group_by=['product'],rank={'k':2},
                               output={'type':'table','columns':['product','revenue','order_count']})
        self.assertEqual(result.value,{'columns':['product','revenue','order_count'],
                                       'rows':[['Gạo',20,1],['Đậu',15,1]]})
        result = self.run_spec('revenue',group_by=['order_date'],rank={'k':1},output={'type':'date'})
        self.assertEqual(result.value,'2026-05-01')
        shop = self.shop()
        shop.tables['price_history'] = [dict(product='Gạo',effective_date='2026-05-01',old_price=8,new_price=10)]
        result = execute(shop,dict(measure='price_increase_effect',period={'kind':'this_month'},params={'product':'Gạo','n':2}))
        self.assertEqual(result.to_dict(),{'type':'list','answer':[2.0,0.0]})
        shop.tables['stock'] = [dict(product='Gạo',qty_base=7,as_of='2026-05-03')]
        self.assertEqual(execute(shop,dict(measure='stock_at_end',period={'kind':'day','date':'2026-05-03'},params={'product':'Gạo'})).value,7)
        shop.tables['stock'][0].pop('as_of')
        self.assertIsInstance(execute(shop,dict(measure='stock_at_end',period={'kind':'all_data'})),Unanswerable)
        shop.tables['other:service'] = [dict(date='2026-05-01',amount=3)]*2
        result = execute(shop,dict(measure='other_tables',period={'kind':'this_month'},params={'table':'other:service','field':'amount'}))
        self.assertEqual(result.value,6)

    def test_order_timestamp_and_null_line_date(self):
        shop=Shop(dict(orders=[dict(order_id='a',order_ts='2026-05-01T08:00:00',status='completed')],
                       lines=[dict(order_id='a',order_date=None,line_amount=10)]),as_of='2026-05-02')
        result=execute(shop,dict(measure='revenue',period={'kind':'day','date':'2026-05-01'}))
        self.assertEqual(result.value,10)
        self.assertEqual(shop.lines(shop.history())[0]['order_date'].isoformat(),'2026-05-01')
        shop=Shop(dict(orders=[dict(order_id='a',status='completed')],
                       lines=[dict(order_id='a',x_ngay='2026-05-01 00:00:00',line_amount=10)]),as_of='2026-05-02')
        self.assertEqual(execute(shop,dict(measure='revenue',period={'kind':'all_data'})).value,10)
        shop=Shop(dict(orders=[dict(order_id='a',status='completed')],
                       lines=[dict(order_id='a',x_ngay='2026-05-01'),dict(order_id='a',x_ngay='2026-05-02')]),as_of='2026-05-02')
        self.assertIsInstance(execute(shop,dict(measure='order_count',period={'kind':'all_data'})),Unanswerable)
        # A truly missing order date must not silently disappear from totals.
        shop=Shop(dict(orders=[dict(order_id='a',order_date=None,status='completed')]),as_of='2026-05-02')
        self.assertIsInstance(execute(shop,dict(measure='order_count',period={'kind':'all_data'})),Unanswerable)

    def test_product_attribute_groups_promoted_and_summarized(self):
        tables=dict(products=[dict(product_id='p',name='Thuốc')],
                    orders=[dict(order_id='a',order_date='2026-05-01',status='completed')],
                    lines=[dict(order_id='a',product_id='p',category=None,line_amount=20)],
                    **{'other:catalogue':[dict(product_id='p',x_nhom_thuoc='Tiêu hóa',is_rx=True)]})
        shop=Shop(tables,as_of='2026-05-01')
        self.assertEqual(shop.products['p']['category'],'Tiêu hóa')
        self.assertIn('Tiêu hóa',summarize(shop)['values']['category']['values'])
        result=execute(shop,dict(measure='revenue',period={'kind':'all_data'},filters=[dict(dim='category',value='Tiêu hóa')]))
        self.assertEqual(result.value,20)
        tables['other:catalogue'].append(dict(product_id='p',x_nhom_thuoc='Conflict'))
        self.assertIsNone(Shop(tables,as_of='2026-05-01').products['p'].get('category'))

    def test_unanswerable_needs_independent_evidence_or_calibration(self):
        self.assertIsInstance(self.run_spec('unanswerable'),Abstain)
        result=self.run_spec('unanswerable',params={'capability_measure':'cogs'})
        self.assertEqual(result.type,'abstain')  # No full source profile proving absence.
        result=self.run_spec('unanswerable',params={'capability_measure':'revenue'})
        self.assertEqual(result.type,'abstain')
        sample=dict(result={'type':'abstain'},unanswerable_vote={'type':'unanswerable'},
                    llm_unanswerable=True,spec_valid=True)
        record=vote([sample],1)
        self.assertEqual(decide(record)['type'],'abstain')
        self.assertEqual(decide(record,{'allow_llm_unanswerable':True})['type'],'abstain')
        sample['capability_failed']=True
        self.assertEqual(decide(vote([sample],1))['type'],'abstain')

    def test_percent_consistency_and_prompt_patterns(self):
        self.assertIsInstance(self.run_spec('revenue',output={'type':'percent'}),Abstain)
        result=self.run_spec('revenue',compare_op='share_of_total',params={'product':'Gạo'},output={'type':'percent'})
        self.assertEqual(result.value,57.14)
        message=build_messages(dict(id='q',question='Growth?',as_of_date='2026-05-03'),self.shop(),'')[0]['content']
        for op in ('pct_change','diff','share_of_total'): self.assertIn(op,message)

    def test_timeout_and_worker_crash_recover_to_next_question(self):
        rows=[dict(id=i,question_id=i,source='synthetic') for i in ('hang','ok','crash','partial','last')]
        task=('synthetic',rows,{},None,None,None)
        started=time.monotonic()
        output=list(isolated_shop(task,timeout=.1,load_timeout=10,worker_target=isolated_test_worker))
        self.assertEqual([r['result']['type'] for r in output],['abstain','number','abstain','abstain','number'])
        self.assertIn('timeout',output[0]['error'])
        self.assertLess(time.monotonic()-started,10)


if __name__ == '__main__': unittest.main()
