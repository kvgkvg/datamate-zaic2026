"""Task 08 regressions: synthetic source evidence only."""
import json
import unittest
from copy import deepcopy
from engine import Shop, execute, Result
from engine.repair import parse_sample, repair_spec
from pipeline.run import execute_shop
from pipeline.vote import vote, decide
from nlu.integration import parse_question_sample


class AnswerPolicyTests(unittest.TestCase):
    def shop(self, **extra):
        tables = dict(
            orders=[dict(order_id='a',order_ts='2026-05-01T10:00:00',status='completed'),
                    dict(order_id='b',order_date='2026-05-02',order_ts='2026-05-02T11:00:00',status='completed')],
            lines=[dict(order_id='a',product_id='p',product_name='Medicine',qty=2,unit_price=12,line_discount=4,unit='box'),
                   dict(order_id='b',product_id='q',product_name='Tea',qty=1,unit_price=7,unit='cup')],
            products=[dict(product_id='p',name='Medicine',base_unit='tablet',active_ingredient='A + B',is_rx=True),
                      dict(product_id='q',name='Tea',base_unit='cup',is_rx=False)],
            unit_conversions=[dict(product='p',unit='box',factor_to_base=10)])
        tables.update(extra)
        return Shop(tables,as_of='2026-05-02')

    def run_query(self, shop=None, **kw):
        return execute(shop or self.shop(),dict(measure='revenue',period=dict(kind='all_data'),**kw))

    def test_engine_gaps_and_outside_period_have_distinct_policy(self):
        s=self.shop(); s.tables['lines'][0]['line_amount']=None
        answer=self.run_query(s)
        self.assertEqual((answer.type,answer.reason_code),('abstain','engine_gap'))
        answer=execute(s,dict(measure='revenue',period=dict(kind='year',year=2020)))
        self.assertEqual((answer.type,answer.reason_code),('unanswerable','period_outside_data'))
        answer=self.run_query(filters=[dict(dim='unknown',value='x')])
        self.assertEqual(answer.type,'abstain')

    def test_absence_requires_source_profile(self):
        q=dict(measure='unanswerable',period=dict(kind='all_data'),params=dict(capability_measure='cogs'))
        s=self.shop()
        self.assertEqual(execute(s,q).type,'abstain')
        s.metadata['profile']={'mappings':{'sales':{'columns':{'sales':{'Price':{'field':'unit_price'}}}}}}
        answer=execute(s,q)
        self.assertEqual((answer.type,answer.reason_code),('unanswerable','info_not_recorded'))
        s=self.shop(); s.metadata['profile']={'mappings':{'sales':{'columns':{'sales':{'Cost':{'field':'cost_per_unit'}}}}}}
        self.assertEqual(execute(s,q).type,'abstain') # Recorded source, broken canonical view.

    def test_derived_amount_quantity_and_dates(self):
        s=self.shop()
        self.assertEqual(self.run_query(s).value,27)
        self.assertEqual(s.tables['lines'][0]['qty_base'],20)
        self.assertEqual(s.metadata['derivations']['line_amount=qty*unit_price-line_discount'],2)
        self.assertIn('qty_base=qty*factor_to_base',self.run_query(s).evidence['derivations'])
        # A header subtotal can fill only a single line, never every line.
        s=Shop(dict(orders=[dict(order_id='a',order_date='2026-05-01',status='completed',goods_total=40)],
                    lines=[dict(order_id='a',product_name='Service')]),as_of='2026-05-01')
        self.assertEqual(self.run_query(s).value,40)
        s=Shop(dict(orders=[dict(order_id='a',order_date='2026-05-01',status='completed',goods_total=40)],
                    lines=[dict(order_id='a',product_name='X'),dict(order_id='a',product_name='Y')]),as_of='2026-05-01')
        self.assertEqual(self.run_query(s).type,'abstain')

    def test_subtotal_guard_preserves_real_undated_rows(self):
        s=Shop(dict(orders=[dict(order_id='book::row:2',status='completed'),dict(order_id='book::row:3',status='completed')],
                    lines=[dict(order_id='book::row:2',product_name='Tea',qty=1,unit_price=9,x_ngay_ban='2026-05-01'),
                           dict(order_id='book::row:3',product_name='Tổng ngày 01/05',line_amount=9)]),as_of='2026-05-01')
        self.assertEqual(self.run_query(s).value,9)
        s=self.shop(); s.tables['orders'].append(dict(order_id='real',status='completed'))
        self.assertEqual(self.run_query(s).type,'abstain')

    def test_scalar_lists_names_and_boolean_filters(self):
        answer=self.run_query(filters=[dict(dim='product_name',op='eq',values=['medicine'])],
                              entities=[dict(dim='product_name',text='Medicine')])
        self.assertEqual(answer.value,20)
        self.assertEqual(self.run_query(filters=[dict(dim='is_rx',value='false')]).value,7)
        self.assertEqual(self.run_query(filters=[dict(dim='is_rx',op='in',values=['true'])]).value,20)
        with self.assertRaises(ValueError):
            repair_spec(dict(measure='revenue',filters=[dict(dim='product',values=['a','b'])]))
        self.assertEqual(self.run_query(filters=[dict(dim='period',value='today')],entities=[dict(dim='shop',text='shop')]).value,27)

    def test_delivery_batch_stock_and_ingredient(self):
        s=self.shop(deliveries=[dict(order_id='a',batch_no='1',delivery_date='2026-05-01',product_name='X'),
                                dict(order_id='a',batch_no='1',delivery_date='2026-05-01',product_name='Y'),
                                dict(order_id='b',batch_no='1',delivery_date='2026-05-01')],
                    stock=[dict(product='Medicine',as_of='2026-05-02',qty_base=11)])
        def run(measure,**kw): return execute(s,dict(measure=measure,period=dict(kind='all_data'),**kw))
        self.assertEqual(run('delivery_batches').value,2)
        self.assertEqual(run('stock_at_end',filters=[dict(dim='product_name',value='medicine')]).value,11)
        self.assertEqual(run('ingredient_revenue',filters=[dict(dim='active_ingredient',values=['a + b'])],
                             entities=[dict(dim='ingredient',text='A + B')]).value,20)
        self.assertEqual(run('ingredient_revenue',params={'ingredient':'A'}).value,0) # No component split.

    def test_stock_cutoff_requires_documented_evidence(self):
        from canon.headers import restore_stock_dates
        s=self.shop(stock=[dict(product='p',qty_base=11)])
        self.assertEqual(restore_stock_dates(s.tables,'Báo cáo tồn kho',s.data_end),0)
        self.assertEqual(restore_stock_dates(s.tables,'Tồn kho là tồn cuối ngày cuối có dữ liệu.',s.data_end),1)
        self.assertEqual(s.tables['stock'][0]['as_of'],s.data_end)
        s.as_of=s.data_end.replace(day=1)
        answer=execute(s,dict(measure='stock_at_end',period={'kind':'day'}))
        self.assertEqual(answer.type,'abstain') # No invented historical snapshot.

    def parse(self,text,**kw):
        spec=dict(measure='revenue',period=dict(kind='all_data'),**kw)
        return parse_question_sample({'spec':spec},dict(question=text,as_of_date='2026-05-02'))[0]

    def test_phrase_ranking_outputs_and_average(self):
        s=self.shop()
        for text,type_,dim,expected in [
            ('Ngày nào doanh thu cao nhất?', 'date','day','2026-05-01'),
            ('Tháng nào doanh thu cao nhất?', 'date_month','month','2026-05'),
            ('Giờ nào doanh thu cao nhất?', 'number','hour',10),
            ('Mặt hàng nào doanh thu thấp nhất?', 'string','product','Tea')]:
            spec=self.parse(text)
            self.assertEqual((spec.output.type,spec.group_by),(type_,[dim]))
            self.assertEqual(execute(s,spec).value,expected)
        spec=self.parse('Top 2 mặt hàng doanh thu nhiều nhất')
        self.assertEqual(execute(s,spec).value,['Medicine','Tea'])
        self.assertEqual(self.parse('Giá trị trung bình một đơn là bao nhiêu?',compare_op='ratio').measure,'avg_order_value')
        self.assertEqual(self.parse('Nhóm hàng chiếm bao nhiêu % doanh thu?').compare_op,'share_of_total')
        self.assertEqual(self.parse('Nhóm khách đóng góp bao nhiêu % doanh thu?').measure,'customer_group_share')
        self.assertEqual(self.parse('Ngày bán tốt nhất',output={'type':'date'}).group_by,['day'])

    def test_tolerant_json_and_truncated_values_remain_abstain(self):
        spec={'measure':'revenue','period':{'kind':'all_data'}}
        parsed,_=parse_sample({'content':'```json\n'+json.dumps(spec)+'\n```'})
        self.assertEqual(parsed.measure,'revenue')
        parsed,_=parse_sample({'content':json.dumps(spec)[:-1]})
        self.assertEqual(parsed.measure,'revenue')
        with self.assertRaises(ValueError):
            parse_sample({'content':'{"measure":"revenue","period":{"kind":"month","month":'})

    def test_execution_and_votes_preserve_policy(self):
        question=dict(id='q',question='Doanh thu?',as_of_date='2026-05-02')
        row=dict(id='sample',question_id='q',source='synthetic',spec=dict(measure='unanswerable',period=dict(kind='all_data')))
        answer=execute_shop(('s',[row],{'q':question},'unused','unused',None),shop=self.shop())[0]
        self.assertEqual(answer['reason_code'],'unverified_unanswerable')
        answer['unanswerable_vote']={'type':'unanswerable'}
        self.assertEqual(decide(vote([answer]),{'allow_llm_unanswerable':True})['type'],'abstain')
        self.assertEqual(decide(vote([dict(result=dict(type='unanswerable',reason_code='period_outside_data'))]))['type'],'unanswerable')


if __name__=='__main__': unittest.main()
