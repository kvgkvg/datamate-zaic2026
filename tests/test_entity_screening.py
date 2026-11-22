"""Task 09: synthetic language and catalogue regressions; no gold inputs."""
import unittest
from engine import Shop, execute, Result, Ambiguous
from engine.query import QuerySpec
from pipeline.run import execute_shop
from nlu.integration import entity_overrides, phrase_repairs


class EntityScreeningTests(unittest.TestCase):
    def shop(self, category='Đồ uống'):
        return Shop(dict(
            products=[dict(product_id='a',name='Nước táo nhỏ',category=category,brand='Vườn'),
                      dict(product_id='b',name='Nước táo lớn',category=category,brand='Vườn')],
            orders=[dict(order_id='o',order_date='2026-05-01',status='completed')],
            lines=[dict(order_id='o',product_id='a',line_amount=10),
                   dict(order_id='o',product_id='b',line_amount=20)]),as_of='2026-05-02')

    def query(self, **kw):
        return dict(measure='revenue',period=dict(kind='all_data'),**kw)

    def test_screening_and_counts(self):
        entities=[dict(dim=d,text=t) for d,t in [('product','mặt hàng'),('product','hàng hóa'),
                  ('customer','trung bình mỗi đơn'),('product','tháng 4/2025'),
                  ('order_id','x'),('date','tháng 4/2025'),('status','huỷ'),
                  ('payment_method','chuyển khoản'),('is_rx','hok kê đơn')]]
        result=execute(self.shop(),self.query(entities=entities))
        self.assertIsInstance(result,Result)
        self.assertEqual(result.value,30)
        self.assertEqual(result.evidence['entity_mentions_dropped'],
                         dict(generic_phrase=2,measure_phrase=1,temporal_phrase=1,non_entity_dim=5))

    def test_category_preference_and_superset_ambiguity(self):
        mentions=[dict(dim='product',text='nuoc tao'),dict(dim='category',text='Nước táo')]
        result=execute(self.shop('Nước táo'),self.query(entities=mentions))
        self.assertIsInstance(result,Result)
        self.assertEqual(result.value,30)
        self.assertEqual({f['dim'] for f in result.evidence['filters']},{'category'})
        self.assertIsInstance(execute(self.shop(),self.query(entities=mentions[:1])),Ambiguous)
        result=execute(self.shop('Nước táo'),self.query(filters=[dict(dim='product',value='nuoc tao')]))
        self.assertEqual(result.value,30)
        # Same-span product/category names inferred from the question prefer category.
        shop=self.shop('Nước táo nhỏ')
        spec=QuerySpec(**self.query())
        self.assertEqual(entity_overrides(spec,'Nước táo nhỏ bán bao nhiêu',shop),['category'])

    def test_unresolved_requires_uncovered_dimension(self):
        mention=[dict(dim='product',text='Không tồn tại')]
        self.assertIsInstance(execute(self.shop(),self.query(entities=mention)),Ambiguous)
        result=execute(self.shop(),self.query(entities=mention,filters=[dict(dim='product_id',value='a')]))
        self.assertEqual(result.value,10)
        result=execute(self.shop(),self.query(entities=mention,filters=[dict(dim='customer',value='missing')]))
        self.assertIsInstance(result,Ambiguous)
        self.assertIsInstance(execute(self.shop(),self.query(entities=mention,
                              filters=[dict(dim='product',value='missing')])),Ambiguous)

    def test_pipeline_logs_drops_without_reinferring_generic_names(self):
        shop=self.shop('Hàng hóa')
        spec=self.query(entities=[dict(dim='product',text='hàng hóa'),
                                  dict(dim='payment_method',text='tiền mặt')])
        sample=dict(id='s',question_id='q',source='synthetic',spec=spec)
        question=dict(question='Hàng hóa bán bao nhiêu?',as_of_date='2026-05-02')
        row=execute_shop(('shop',[sample],{'q':question},None,None,None),shop=shop)[0]
        self.assertEqual(row['entity_mentions_dropped'],dict(generic_phrase=1,non_entity_dim=1))
        self.assertEqual(row['entity_filter_additions'],[])
        self.assertEqual(row['result']['answer'],30)

    def test_brand_is_an_entity(self):
        result=execute(self.shop(),self.query(entities=[dict(dim='brand',text='vuon')]))
        self.assertEqual(result.value,30)

    def test_payment_return_disambiguation(self):
        for cue in ('trả bằng tiền mặt','trả qua chuyển khoản','thanh toán bằng COD','tra bang ck'):
            spec=self.query(filters=[dict(dim='status',value='returned'),dict(dim='payment_method',value='cash')])
            self.assertIn('phrase:payment_not_returned',phrase_repairs(spec,cue))
            self.assertEqual([f['dim'] for f in spec['filters']],['payment_method'])
        for question in ('đơn trả hàng trả bằng tiền mặt', 'đơn hoàn trả thanh toán bằng COD', 'đơn returned trả qua ck'):
            spec=self.query(filters=[dict(dim='status',value='returned')])
            phrase_repairs(spec,question)
            self.assertEqual(len(spec['filters']),1)


if __name__=='__main__': unittest.main()
