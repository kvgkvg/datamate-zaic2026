import copy
import unittest
from datetime import date as D
from engine import Shop, Unanswerable, evaluate
from engine.period import Period
from engine.measures import REGISTRY, rounded


def fixture():
    products=[dict(product_id='A',name='Thuốc (M)',category='Thuốc',base_unit='viên',cost_base=3,is_rx=True,active_ingredient='A + B',is_made_to_order=False),
              dict(product_id='B',name='B (l)',category='Khác',base_unit='chai',cost_base=2,is_rx=False,active_ingredient='B',is_made_to_order=False),
              dict(product_id='C',name='Pha chế',category='Khác',base_unit='ly',cost_base=1,is_rx=False,active_ingredient='',is_made_to_order=True)]
    orders=[]; lines=[]
    for i,d,status,customer,payment in [
        (0,'2024-02-28','completed','C1','debt'),(1,'2024-03-01','completed','C1','debt'),
        (2,'2024-03-02','completed','C1','cash'),(3,'2024-03-02','delivering','C1','transfer'),
        (4,'2024-03-03','cancelled','C2','debt'),(5,'2024-03-03','returned','C2','debt'),
        (6,'2024-03-04','completed',None,'cash'),(7,'2024-03-04','completed','C2','cod'),
        (8,'2024-03-05','completed','C2','debt'),(9,'2024-03-12','completed','C2','cash')]:
        orders.append(dict(order_id=str(i),order_date=d,order_ts=d+f'T{6+i%4*4:02d}:00:00',status=status,customer_id=customer,customer_name={'C1':'Chị Ánh','C2':'Bình',None:'Khách lẻ'}[customer],customer_group='VIP',payment_method=payment,staff_id='S1' if i%2 else 'S2',staff_name='Lan' if i%2 else 'Mai',channel='online',is_marketplace=i==8,payable_total=100,paid_at_order=10,is_walkin=customer is None))
        product='B' if i in (0,2) else 'A'
        lines.append(dict(order_id=str(i),line_no=1,product_id=product,product_name='B (l)' if product=='B' else 'Thuốc (M)',qty=2,qty_base=20 if product=='A' else 2,unit='hộp' if product=='A' else 'chai',unit_price=50,line_amount=90,cost_per_unit=20,is_non_goods=False))
    lines.append(dict(order_id='1',line_no=2,product_name='Phí phục vụ',qty=1,qty_base=1,unit='lần',unit_price=10,line_amount=10,cost_per_unit=0,is_non_goods=True))
    return dict(orders=orders,lines=lines,products=products,
        customers=[dict(customer_id='C1',name='Chị Ánh',registered_date='2024-02-01'),dict(customer_id='C2',name='Bình',registered_date='2024-03-01'),dict(customer_id='C3',name='Chưa mua',registered_date='2024-03-02')],
        unit_conversions=[dict(product='A',unit='hộp',factor_to_base=10),dict(product='A',unit='thùng',factor_to_base=100)],
        payments=[dict(order_id='1',pay_date='2024-03-01',amount=20),dict(order_id='1',pay_date='2024-03-03',amount=30),dict(order_id='1',pay_date='2024-03-11',amount=50),dict(order_id='0',pay_date='2024-03-04',amount=20),dict(order_id='5',pay_date='2024-03-04',amount=5),dict(order_id='5',pay_date='2024-03-04',amount=-10)],
        purchases=[dict(receipt_id='R1',date='2024-03-01',supplier='X',status='completed',product='A',qty=2,unit='hộp',unit_price=10,line_amount=20,receipt_total=80),dict(receipt_id='R1',date='2024-03-01',supplier='X',status='completed',product='A',qty=3,unit='hộp',unit_price=20,line_amount=60,receipt_total=80),dict(receipt_id='R2',date='2024-03-02',supplier='Y',status='cancelled',product='A',qty=10,unit='hộp',unit_price=30,line_amount=300,receipt_total=300)],
        expenses=[dict(date='2024-03-01',amount=10),dict(month='2024-03',amount=30)],
        stock=[dict(product='A',as_of='2024-03-10',qty_base=123),dict(product='B',as_of='2024-03-10',qty_base=0),dict(product='C',as_of='2024-03-10',qty_base=0)],
        lots=[dict(lot_id='L1',product='A',expiry='2024-03-10',qty_in=25,unit_cost=2,received_date='2024-02-01'),dict(lot_id='L2',product='A',expiry='2024-03-20',qty_in=10,unit_cost=3,received_date='2024-02-01'),dict(lot_id='L3',product='B',expiry='2024-03-09',qty_in=20,unit_cost=1,received_date='2024-02-01'),dict(lot_id='L4',product='A',expiry='2024-03-11',qty_in=20,unit_cost=8,received_date='2024-02-01')],
        line_lots=[dict(order_id='1',product='A',lot_id='L1',qty=20),dict(order_id='3',product='A',lot_id='L4',qty=20),dict(order_id='5',product='A',lot_id='L2',qty=10)],
        deliveries=[dict(order_id='5',batch_no='1',delivery_date='2024-03-04'),dict(order_id='5',batch_no='2',delivery_date='2024-03-05'),dict(order_id='5',batch_no='3',delivery_date='2024-03-11')],
        price_history=[dict(product='A',effective_date='2024-03-02',old_price=4,new_price=5),dict(product='A',effective_date='2024-03-03',old_price=5,new_price=4),dict(product='A',effective_date='2024-03-04',old_price=4,new_price=5)],
        other_repairs=[dict(date='2024-03-01',amount=10,plate='A'),dict(date='2024-03-01',amount=10,plate='A'),dict(date='2024-03-11',amount=30,plate='B')])


class MeasureTests(unittest.TestCase):
    def setUp(self):
        self.tables=fixture(); self.shop=Shop(self.tables,as_of='2024-03-10'); self.p=Period(D(2024,3,1),D(2024,3,10)); self.seen=set()
    def m(self,name,expected=None,filters=(),**kw):
        self.seen.add(name); result=evaluate(name,self.shop,self.p,filters,**kw)
        if expected is not None: self.assertEqual(result,expected,name)
        return result
    def test_sales_every_measure(self):
        self.m('revenue',550); self.m('order_count',6); self.m('cancelled_order_count',1); self.m('returned_order_count',1)
        self.assertAlmostEqual(self.m('cancel_rate'),100/8)
        self.m('avg_order_value',92); self.m('qty_sold_base',102); self.m('qty_sold_base',2,unit='chai')
        self.m('distinct_customers',2); self.m('new_customers',1); self.m('orders_per_customer',2.5)
        self.m('cogs',240); self.m('gross_profit',310); self.m('net_profit',270)
        for name in ('payment_method_revenue','channel_revenue','customer_group_revenue'): self.m(name,550)
        for name in ('payment_method_share','channel_share','customer_group_share'): self.m(name,100)
        self.assertAlmostEqual(self.m('customer_group_share',filters=[{'dim':'customer_group','value':'VIP'}]),460/550*100)
        self.assertEqual(rounded(2.5),3); self.assertEqual(rounded(1.005,2),1.01)
    def test_purchase_every_measure(self):
        self.m('purchase_total',80); self.m('purchase_count',1); self.m('avg_purchase_price',16)
        self.m('supplier_ranking_money',80); self.m('supplier_ranking_receipts',1)
        for r in self.tables['purchases']: r['line_amount']=None
        self.shop=Shop(self.tables,as_of='2024-03-10'); self.m('purchase_total',80)
    def test_debt_every_measure(self):
        # C0=70,C1=50,C2/C3/C5/C6=90; COD,marketplace,cancel excluded.
        self.m('debt_outstanding_at',475); self.m('debt_age',11)
        self.m('new_debt',170); self.m('debt_collected',55)
    def test_stock_every_measure(self):
        self.m('stock_at_end',123); self.m('stock_value',369)
        self.assertEqual([r['product'] for r in self.m('out_of_stock_items')],['B'])
        self.m('stock_in_big_units',[1,23],filters=[{'dim':'product','value':'A'}])
        self.m('stock_in_big_units',[12,3],filters=[{'dim':'product','value':'A'}],unit='hộp')
        self.assertEqual(self.m('unsold_items'),[])
        t=copy.deepcopy(self.tables);t['orders'][2]['status']='cancelled'
        self.assertEqual([r['product'] for r in evaluate('unsold_items',Shop(t,as_of='2024-03-10'),self.p)],['B'])
    def test_prices_lots_industry(self):
        p=Period(D(2024,3,3),D(2024,3,3))
        self.assertEqual(evaluate('price_on',self.shop,p,[{'dim':'product','value':'A'}]),5)
        self.m('price_increase_effect',[20,20],filters=[{'dim':'product','value':'A'}],n=2,new_price=5)
        self.assertEqual([r['lot_id'] for r in self.m('expiring_lots',n=10)],['L1','L2'])
        self.m('expiring_lots_value',40,n=10)
        self.assertEqual(self.m('nearest_expiry_lot')['lot_id'],'L1')
        self.assertAlmostEqual(self.m('rx_share'),450/550*100) # fee is non-rx in denominator
        self.m('ingredient_revenue',450,ingredient='A + B');self.m('ingredient_revenue',0,ingredient='A')
        self.m('size_revenue',450,size='M');self.m('size_revenue',90,size='L')
        self.m('delivery_batches',2); self.m('shift_revenue',190,shift='morning');self.m('shift_revenue',360,shift='afternoon')
        self.m('new_members',2); self.m('weekday_average_revenue',55)
        self.m('other_tables',20,table='other_repairs',field='amount');self.m('other_tables',2,table='other_repairs',aggregation='count')
    def test_rank_winners_every_measure(self):
        self.m('hourly_peak',14);self.m('busiest_day',D(2024,3,2));self.m('loyal_customer','C1');self.m('big_spender','C1')
        self.m('most_cancelling_customer','C2');self.m('most_popular_item','A');self.m('hardest_working_staff','S1');self.m('staff_best_seller','S1')
    def test_stock_ledger_and_missing(self):
        t=fixture(); t['stock_ledger']=[dict(product='A',ts='2024-03-01T08:00:00',balance=100),dict(product='A',ts='2024-03-10T23:00:00',delta=5),dict(product='A',ts='2024-03-11T00:00:00',balance=0)]
        self.assertEqual(evaluate('stock_at_end',Shop(t,as_of='2024-03-10'),self.p),123)
        self.assertEqual(evaluate('stock_at_end',Shop(t,as_of='2024-03-10'),Period(D(2024,3,1),D(2024,3,1)),[{'dim':'product','value':'A'}]),100)
        for name,table in [('revenue','lines'),('cogs','lines'),('debt_outstanding_at','payments'),('purchase_total','purchases'),('expiring_lots','line_lots'),('net_profit','expenses')]:
            t=fixture();del t[table]
            with self.assertRaises(Unanswerable,msg=name): evaluate(name,Shop(t,as_of='2024-03-10'),self.p)
        with self.assertRaises(Unanswerable): evaluate('stock_at_end',self.shop,Period(D(2024,3,1),D(2024,3,2)))
    def test_customer_identity(self):
        t=fixture()
        for r in t['orders']: r['customer_id']=None
        t.pop('customers');s=Shop(t,as_of='2024-03-10')
        a=dict(customer_name=' Chị Ánh! ',customer_phone='090-123')
        b=dict(customer_name='chị ánh',customer_phone='090123')
        self.assertEqual(s.customer_key(a),s.customer_key(b))
        self.assertNotEqual(s.customer_key(a),s.customer_key(dict(b,customer_phone='090124')))
        self.assertNotEqual(s.customer_key(a),s.customer_key(dict(b,customer_name='Chị Anh')))
        self.assertIsNone(s.customer_key({'customer_name':'Khách lẻ'}))
        self.assertIsNone(self.shop.customer_key({'customer_name':'Named but no code'}))

class EdgeCaseTests(unittest.TestCase):
    def setUp(self): self.p=Period(D(2024,3,1),D(2024,3,10))
    def test_service_count_declared_cells(self):
        tables=fixture()
        with self.assertRaises(Unanswerable):
            evaluate('service_count',Shop(tables,as_of='2024-03-10'),self.p,field='jobs')
        tables['lines']=[dict(order_id='1',jobs='wash;repair',line_amount=100,
            convention_multi={'jobs':dict(separator=';',meaning='services',amount_allocation='unspecified')})]
        self.assertEqual(evaluate('service_count',Shop(tables,as_of='2024-03-10'),self.p,field='jobs'),2)
    def test_missing_irrelevant_cost_does_not_block_profit(self):
        t=fixture();t['lines'][4]['cost_per_unit']=None
        self.assertEqual(evaluate('gross_profit',Shop(t,as_of='2024-03-10'),self.p),310)
        t['lines'][1]['cost_per_unit']=None
        with self.assertRaises(Unanswerable): evaluate('gross_profit',Shop(t,as_of='2024-03-10'),self.p)
    def test_revenue_needs_no_conversion(self):
        t=fixture();t.pop('unit_conversions')
        for r in t['lines']:r['qty_base']=None
        s=Shop(t,as_of='2024-03-10')
        self.assertEqual(evaluate('revenue',s,self.p),550)
        with self.assertRaises(Unanswerable):evaluate('qty_sold_base',s,self.p)
    def test_unknown_non_rx_and_exact_ingredient(self):
        t=fixture();t['products'][1]['is_rx']=None
        self.assertAlmostEqual(evaluate('rx_share',Shop(t,as_of='2024-03-10'),self.p),450/550*100)
        self.assertEqual(evaluate('ingredient_revenue',Shop(t,as_of='2024-03-10'),self.p,ingredient='A'),0)
    def test_historical_stock_bridge_and_missing_origin(self):
        t=fixture();t['stock']=[dict(product='A',as_of='2024-03-01',qty_base=20)]
        t['stock_ledger']=[dict(product='A',ts='2024-03-02T10:00:00',delta=-5),dict(product='A',ts='2024-03-11T01:00:00',delta=100)]
        self.assertEqual(evaluate('stock_at_end',Shop(t,as_of='2024-03-10'),self.p),15)
        t['stock']=[]
        with self.assertRaises(Unanswerable):evaluate('stock_at_end',Shop(t,as_of='2024-03-10'),self.p)
    def test_as_of_hides_future_but_keeps_return_status(self):
        t=fixture();t['orders'][9]['status']=None
        s=Shop(t,as_of='2024-03-10')
        self.assertEqual(evaluate('revenue',s,self.p),550)
        t['orders'][1]['status']='returned'
        self.assertEqual(evaluate('revenue',Shop(t,as_of='2024-03-10'),self.p),450)
    def test_debt_age_filter_and_same_day_payments(self):
        s=Shop(fixture(),as_of='2024-03-10')
        self.assertEqual(evaluate('debt_outstanding_at',s,self.p,[dict(dim='debt_age',op='gt',value=9)]),70)
        self.assertEqual(evaluate('debt_outstanding_at',s,self.p,[dict(dim='debt_age',op='ge',value=9)]),120)
    def test_out_of_stock_requires_retail_flag(self):
        t=fixture();t['products'][1]['is_made_to_order']=None
        with self.assertRaises(Unanswerable):evaluate('out_of_stock_items',Shop(t,as_of='2024-03-10'),self.p)
    def test_lot_state_and_boundaries(self):
        t=fixture();t['lots'].append(dict(lot_id='future',product='A',expiry='2024-03-11',qty_in=100,unit_cost=1,received_date='2024-03-11'))
        s=Shop(t,as_of='2024-03-10')
        self.assertEqual([r['lot_id'] for r in evaluate('expiring_lots',s,self.p,n=0)],['L1'])
        self.assertEqual(evaluate('expiring_lots_value',s,self.p,n=0),10)
    def test_duplicates_outside_order_tables_are_real(self):
        self.assertEqual(evaluate('other_tables',Shop(fixture(),as_of='2024-03-10'),self.p,table='other_repairs',aggregation='count'),2)


if __name__ == '__main__':
    unittest.main()
