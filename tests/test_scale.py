"""Offline scale and cardinality regressions, using synthetic inputs only."""
import unittest
import pandas as pd
from canon.builder import number, build
from canon.money import parse_money_column, unit_scale, repair_order_amounts
from engine.core import Shop
from engine.vector import frame
from engine.catalog import render_catalog


class ScaleTests(unittest.TestCase):
    def test_million_decimal_coefficient(self):
        for value, expected in [('1,45tr',1450000),('1,145tr',1145000),('1.8tr',1800000),('-1,45tr',-1450000)]:
            for decimal in ['auto','.',',']:
                with self.subTest(value=value,decimal=decimal):
                    self.assertEqual(number(value,decimal),expected)

    def test_column_convention_overrides_profile(self):
        values, decision = parse_money_column(pd.Series(['45,000.0000','33,500.0000',None]), ',')
        self.assertEqual(decision,'.'); self.assertEqual(values[:2].tolist(),[45000,33500])
        values, decision = parse_money_column(pd.Series(['38.000','120.000','0']), '.')
        self.assertEqual(decision,'group_dot');self.assertEqual(values.tolist(),[38000,120000,0])

    def test_majority_decimal_is_not_per_value_grouping(self):
        values,_ = parse_money_column(pd.Series(['1.25','2.50','1.234']), '.')
        self.assertEqual(values.tolist(),[1.25,2.5,1.234])
        values,_ = parse_money_column(pd.Series(['1.25','1.234']))
        self.assertEqual(values.tolist(),[1.25,1.234])

    def test_readme_scale_and_quantity_isolation(self):
        for cue in ['nghìn đồng','Đơn vị: nghìn','x1000']:
            self.assertEqual(unit_scale(cue),1000)
        p=dict(shop='synthetic',tables=[dict(name='s',role='sales',sources=[dict(name='s')])],
               mappings={'s':dict(columns={'s':{c:dict(field=c,description='') for c in ['order_id','qty','unit_price','line_amount']}})})
        tables,_=build(p,{'s':pd.DataFrame(dict(order_id=['a'],qty=['2'],unit_price=['38'],line_amount=['76']))},readme='đơn vị: nghìn')
        self.assertEqual(tables['lines'].qty.iloc[0],2)
        self.assertEqual(tables['lines'].line_amount.iloc[0],76000)

    def test_repeated_order_total_with_independent_evidence(self):
        tables=dict(lines=pd.DataFrame(dict(order_id=['a','a','b','b'],qty=[1,2,1,1],unit_price=[10,20,25,25],line_amount=[50,50,25,25])),
                    orders=pd.DataFrame(dict(order_id=['a','b'],payable_total=[50,50])))
        self.assertEqual(repair_order_amounts(tables),2)
        self.assertEqual(tables['lines'].line_amount.tolist(),[10,40,25,25])

    def test_repeated_payable_total_can_include_shipping(self):
        tables=dict(lines=pd.DataFrame(dict(order_id=['a','a'],qty=[1,2],unit_price=[10,20],line_amount=[55,55])),
                    orders=pd.DataFrame(dict(order_id=['a'],payable_total=[55],shipping_fee=[5])))
        self.assertEqual(repair_order_amounts(tables),2)
        self.assertEqual(tables['lines'].line_amount.tolist(),[10,40])
        self.assertEqual(tables['orders'].goods_total.iloc[0],50)
        self.assertEqual(tables['orders'].payable_total.iloc[0],55)

    def test_rare_equal_discounted_lines_are_not_a_column_mapping_error(self):
        tables=dict(lines=pd.DataFrame(dict(order_id=['a','a','b','b','c','c'],qty=[1]*6,unit_price=[12,12,10,20,10,20],line_amount=[11,11,10,20,10,20])),
                    orders=pd.DataFrame(dict(order_id=['a','b','c'],payable_total=[11,30,30])))
        self.assertEqual(repair_order_amounts(tables),0)
        self.assertEqual(tables['lines'].line_amount[:2].tolist(),[11,11])

    def test_duplicate_headers_and_multiple_payments_cannot_multiply(self):
        tables=dict(orders=[dict(order_id='a',order_date='2026-01-01',status='completed')]*2,
                    lines=[dict(order_id='a',qty=1,unit_price=10,line_amount=10),dict(order_id='a',qty=2,unit_price=20,line_amount=40)],
                    payments=[dict(order_id='a',amount=10),dict(order_id='a',amount=40)])
        shop=Shop(tables)
        self.assertEqual(len(shop.tables['orders']),1)
        self.assertEqual(len(frame(shop,'lines')),2)
        self.assertEqual(frame(shop,'lines').line_amount.sum(),50)
        self.assertEqual(len(shop.payments_by_order['a']),2)

    def test_catalog_intent_clarifications(self):
        text=render_catalog()
        for phrase in ['NHIỀU ĐƠN','baseline morning','theo số lượng nhập','trung bình mỗi thứ X','category filter','rank desc k=1','doanh thu/số đơn','chỉ khi hỏi']:
            self.assertIn(phrase,text)
