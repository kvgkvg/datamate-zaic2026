"""Input-only regressions for export furniture, date recovery and entity identity."""
import unittest
from datetime import date
import pandas as pd
from canon.builder import build
from canon.profile import Profile
from engine import Shop, EntityResolver, Ambiguous, execute, Result


class Task11Tests(unittest.TestCase):
    def test_builder_excludes_export_rows_before_fill(self):
        fields = dict(ID='order_id', Date='order_date', Item='product_name', Qty='qty', Price='unit_price')
        p = Profile.model_validate(dict(shop='synthetic', tables=[dict(name='s', role='sales', sources=[dict(name='s')])],
            mappings={'s':dict(columns={'s':{k:dict(field=v,description=k) for k,v in fields.items()}})}))
        raw = pd.DataFrame([['O1','2026-01-01','Tea',2,10], list(fields),
                            [None,None,'TỔNG NGÀY 01/01',None,None], [None]*5,
                            [None,'Ghi chú: số liệu ghi tay',None,None,None],
                            ['O2',None,'Real undated sale',1,20]], columns=list(fields))
        tables, diagnostics = build(p, {'s':raw})
        self.assertEqual(tables['orders'].order_id.tolist(), ['O1','O2'])
        self.assertEqual(len(tables['lines']), 2)
        self.assertTrue(pd.isna(tables['orders'].iloc[1].order_date))
        self.assertEqual(sum(m.get('excluded_export_rows',0) for m in diagnostics['parse']),4)

    def test_builder_timestamp_and_line_header_propagation(self):
        p = Profile.model_validate(dict(shop='synthetic', tables=[dict(name='s', role='lines', sources=[dict(name='s')])],
            mappings={'s':dict(columns={'s':{k:dict(field=k,description=k) for k in ['order_id','order_date','order_ts','customer_name']}})}))
        tables, _ = build(p, {'s':pd.DataFrame([dict(order_id='o',order_date=None,
                            order_ts='2026-02-03 10:30:00',customer_name='Buyer')])})
        self.assertEqual(tables['orders'].iloc[0].order_date, date(2026,2,3))
        self.assertEqual(tables['orders'].iloc[0].customer_name,'Buyer')

    def test_engine_recovers_dates_from_lines_and_timestamp(self):
        shop = Shop(dict(orders=[dict(order_id='a',status='completed'),
                                dict(order_id='b',order_ts='2026-01-02 12:00:00',status='completed')],
                         lines=[dict(order_id='a',order_date='2026-01-01',line_amount=10),
                                dict(order_id='b',line_amount=20)]),as_of='2026-01-03')
        answer = execute(shop,dict(measure='revenue',period=dict(kind='all_data')))
        self.assertIsInstance(answer,Result); self.assertEqual(answer.value,30)
        conflict = Shop(dict(orders=[dict(order_id='a',status='completed')],lines=[
            dict(order_id='a',order_date='2026-01-01'),dict(order_id='a',order_date='2026-01-02')]),as_of='2026-01-03')
        self.assertEqual(execute(conflict,dict(measure='order_count',period=dict(kind='all_data'))).type,'abstain')

    def shop(self, products):
        return Shop(dict(products=products,orders=[dict(order_id='o',order_date='2026-01-01',status='completed')]),as_of='2026-01-02')

    def test_matching_packaging_reordering_and_category(self):
        resolver=EntityResolver(self.shop([dict(product_id='p1',name='Vitamin C 500mg hộp 10 vỉ',category='Bổ sung'),
                                          dict(product_id='p2',name='Trà đào',category='Trà'),
                                          dict(product_id='p3',name='Trà đào thêm thạch',category='Trà')]))
        self.assertEqual(resolver.resolve('product','vitamin c 500 mg').code,'p1')
        self.assertEqual(resolver.resolve('product','10 vỉ Vitamin C hộp 500mg').code,'p1')
        self.assertEqual(resolver.resolve_filter('product','TRA')[0],'category')
        self.assertEqual(resolver.resolve('product','tra dao').code,'p2')
        self.assertEqual(resolver.resolve('product','P1').code,'p1')
        with self.assertRaises(Ambiguous): resolver.resolve('product','Vitamin C 250mg')
        from engine.query import entity_score
        self.assertEqual(entity_score('H10V','hộp 10 vỉ'),94)


    def test_duplicate_names_with_and_without_codes(self):
        resolver=EntityResolver(self.shop([dict(product_id='B',name='Cà phê'),dict(product_id='A',name='CA  PHE')]))
        self.assertEqual([c.code for c in resolver.candidates('product','ca phe')[:2]],['A','B'])
        with self.assertRaises(Ambiguous):resolver.resolve('product','ca phe')
        self.assertEqual(resolver.resolve('product','B').code,'B')
        shop=Shop(dict(lines=[dict(order_id='o',product_name='Cà phê',line_amount=10),
                             dict(order_id='o',product_name='CA  PHE',line_amount=20)],
                       orders=[dict(order_id='o',order_date='2026-01-01',status='completed')]),as_of='2026-01-02')
        result=execute(shop,dict(measure='revenue',period=dict(kind='all_data'),filters=[dict(dim='product',value='ca phe')]))
        self.assertIsInstance(result,Result);self.assertEqual(result.value,30)


if __name__=='__main__':unittest.main()
