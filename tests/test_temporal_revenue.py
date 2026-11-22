"""TASK 07: language resources and sales invariants, synthetic fixtures only."""
import json
import unittest
from datetime import date
from engine import Shop, execute
from engine.period import resolve
from engine.query import QuerySpec
from engine.errors import Ambiguous
from nlu.normalize import normalize, fold
from nlu.temporal import tag
from nlu.integration import temporal_overrides, entity_overrides
from pipeline.prompt import build_messages
from pipeline.run import execute_shop


class TemporalTests(unittest.TestCase):
    today = '2026-03-31'

    def test_language_lexicon_and_context(self):
        self.assertEqual(normalize('  DTHU   bua qua la bn? '),'doanh thu hôm qua là bao nhiêu?')
        for variant in ('hqua','hqa','bữa qua','bua qua'):
            self.assertEqual(normalize(variant),'hôm qua')
        for variant in ('hnay','bữa nay','bua nay'):
            self.assertEqual(normalize(variant),'hôm nay')
            self.assertEqual(normalize(normalize(variant)),'hôm nay')
        self.assertEqual(normalize('ko sp 20k z?'),'không sản phẩm 20 nghìn vậy?')
        self.assertEqual(normalize('k dc vs thg trc'),'không được so với tháng trước')
        self.assertEqual(normalize('đh kh nv ncc trieu'),'đơn hàng khách hàng nhân viên nhà cung cấp triệu')
        self.assertEqual(normalize('HÔM QUA'),normalize('HÔM QUA'))
        self.assertEqual(normalize(normalize('dthu hqua bn')),normalize('dthu hqua bn'))

    def test_every_temporal_pattern_with_and_without_accents(self):
        # Expected resolved dates test semantics, independently of PeriodSpec spelling.
        cases = [
            ('hôm nay','2026-03-31','2026-03-31'),
            ('hôm qua','2026-03-30','2026-03-30'),
            ('hôm kia','2026-03-29','2026-03-29'),
            ('ngày 2/3','2026-03-02','2026-03-02'),
            ('ngày 2/3/2025','2025-03-02','2025-03-02'),
            ('ngày 2 tháng 3 năm 2025','2025-03-02','2025-03-02'),
            ('tuần này','2026-03-30','2026-03-31'),
            ('tuần trước','2026-03-23','2026-03-29'),
            ('tuần rồi','2026-03-23','2026-03-29'),
            ('tháng này','2026-03-01','2026-03-31'),
            ('tháng trước','2026-02-01','2026-02-28'),
            ('tháng rồi','2026-02-01','2026-02-28'),
            ('tháng 12/2025','2025-12-01','2025-12-31'),
            ('tháng 1 năm 2025','2025-01-01','2025-01-31'),
            ('tháng 12','2025-12-01','2025-12-31'),
            ('tháng 2','2026-02-01','2026-02-28'),
            ('quý 4','2025-10-01','2025-12-31'),
            ('quý II/2024','2024-04-01','2024-06-30'),
            ('năm 2025','2025-01-01','2025-12-31'),
            ('năm nay','2026-01-01','2026-12-31'),
            ('doanh thu năm nay','2026-01-01','2026-12-31'),
            ('năm ngoái','2025-01-01','2025-12-31'),
            ('từ đầu năm tới nay','2026-01-01','2026-03-31'),
            ('từ đầu tháng đến nay','2026-03-01','2026-03-31'),
            ('7 ngày gần nhất','2026-03-25','2026-03-31'),
            ('2 tuần qua','2026-03-18','2026-03-31'),
            ('1 tháng qua','2026-03-01','2026-03-31'),
            ('từ 1/2/2025 đến 3/2/2025','2025-02-01','2025-02-03'),
            ('từ ngày 1/1 đến hết hnay','2026-01-01','2026-03-31'),
            ('từ tháng 1 đến tháng 2 năm 2025','2025-01-01','2025-02-28'),
            ('từ hôm qua đến hôm nay','2026-03-30','2026-03-31'),
            ('đến hết ngày 2/3/2025','2020-01-01','2025-03-02'),
            ('tính đến hôm nay','2020-01-01','2026-03-31'),
        ]
        for text, start, end in cases:
            for form in (text,fold(text)):
                with self.subTest(form=form):
                    rows=tag(form,self.today)
                    self.assertEqual(len(rows),1)
                    p=resolve(rows[0].period,self.today,date(2020,1,1),date(2027,1,1))
                    self.assertEqual((str(p.start),str(p.end)),(start,end))
                    self.assertEqual(rows[0].role,'cutoff' if rows[0].period.kind=='until_end_of_day' else 'main')

    def test_modifiers_compare_lunar_and_ambiguity(self):
        for text in ('tuần trước ca chiều','tuan truoc ca chieu'):
            p=resolve(tag(text,self.today)[0].period,self.today)
            self.assertEqual((str(p.start),str(p.end),p.hours),('2026-03-23','2026-03-29',(14,21)))
        for text in ('thứ hai tháng này','thu 2 thang nay','tháng này chủ nhật'):
            p=resolve(tag(text,self.today)[0].period,self.today)
            self.assertEqual(p.weekday,6 if 'nhật' in text else 0)
        for text in ('hôm qua 14 giờ','hom qua luc 14h','hôm qua giờ 14'):
            self.assertEqual(resolve(tag(text,self.today)[0].period,self.today).hours,(14,14))
        for expression in ('tháng trước','kỳ trước','cùng kỳ năm trước','tuần trước','hôm qua'):
            text='tháng này so với '+expression
            for form in (text,fold(text)):
                rows=tag(form,self.today)
                self.assertEqual([m.role for m in rows],['main','compare'])
                cp=resolve(rows[1].period,self.today)
                if expression=='tháng trước': self.assertEqual(str(cp.end),'2026-02-28')
                if expression=='cùng kỳ năm trước': self.assertEqual(str(cp.start),'2025-03-01')
        rows=tag('ca chiều so với ca sáng',self.today)
        self.assertEqual([m.period.shift for m in rows],['afternoon','morning'])
        rows=tag('ca chieu so voi ca sang',self.today)
        self.assertEqual([m.period.shift for m in rows],['afternoon','morning'])
        for text,kind in [('Tết năm 2025','tet'),('truoc tet 2025','before_tet'),('dịp Tết','tet')]:
            self.assertEqual(tag(text,self.today)[0].period.kind,kind)
        # Synthetic lunar calendar verifies date lookup, including leap-row exclusion.
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'calendar.csv'
            path.write_text('date,lunar_year,lunar_month,lunar_day,lunar_leap\n2025-01-22,2024,12,23,false\n2025-02-07,2025,1,10,false\n')
            for text in ('Tết năm 2025','tet nam 2025'):
                p=resolve(tag(text,self.today)[0].period,self.today,calendar_path=path)
                self.assertEqual((str(p.start),str(p.end)),('2025-01-22','2025-02-07'))
            p=resolve(tag('trước Tết năm 2025',self.today)[0].period,self.today,calendar_path=path)
            self.assertEqual((str(p.start),str(p.end)),('2025-01-05','2025-01-21'))
        self.assertEqual(len(tag('tháng 1 và tháng 2',self.today)),2)
        self.assertEqual(tag('ngày 31/2/2025',self.today),[])

    def test_prompt_and_conservative_corrections(self):
        shop=Shop(dict(orders=[],lines=[]),as_of=self.today)
        question=dict(id='q',question='dthu hqua bn',as_of_date=self.today)
        message=json.loads(build_messages(question,shop,'')[1]['content'])
        self.assertEqual(message['question'],question['question'])
        self.assertEqual(message['normalized_question'],'doanh thu hôm qua bao nhiêu')
        self.assertEqual(message['Kỳ nhận diện'][0]['resolved']['start'],'2026-03-30')
        spec=QuerySpec(measure='revenue',period={'kind':'all_data'})
        self.assertEqual(temporal_overrides(spec,question),['period'])
        spec.period=__import__('engine.period',fromlist=['PeriodSpec']).PeriodSpec(kind='all_data')
        self.assertEqual(temporal_overrides(spec,dict(question='tháng 1 và tháng 2',as_of_date=self.today)),[])
        spec.output.type='percent'
        q=dict(question='tháng này so với tháng trước chênh bao nhiêu %',as_of_date=self.today)
        temporal_overrides(spec,q)
        self.assertEqual(spec.compare_op,'pct_change')
        self.assertEqual(str(spec.compare_period.end),'2026-02-28')
        spec.compare_op=None
        q['question']='tháng này so với tháng trước chênh lệch bao nhiêu'
        temporal_overrides(spec,q)
        self.assertEqual((spec.compare_op,spec.output.type),('diff','number'))


class SalesTests(unittest.TestCase):
    def test_header_authority_partial_return_asof_and_date_range(self):
        orders=[dict(order_id=k,order_date=d,status=s,order_ts=d+'T14:30:00') for k,d,s in
                [('a','2026-03-30','completed'),('b','2026-03-30','returned'),
                 ('c','2026-03-30','cancelled'),('d','2026-04-01','completed'),
                 ('e','2026-03-30','completed')]]
        lines=[dict(order_id=k,product_name='Gạo',line_amount=100,status='completed',
                    order_date='2026-03-30',order_ts='2026-03-30T08:00:00',returned_qty=1 if k=='e' else 0)
               for k in 'abcde']
        shop=Shop(dict(orders=orders,lines=lines),as_of='2026-03-31')
        for period in [dict(kind='day',date='2026-03-30'),dict(kind='date_range',start='2026-03-30',end='2026-03-30'),
                       dict(kind='shift',shift='afternoon',within=dict(kind='day',date='2026-03-30'))]:
            result=execute(shop,dict(measure='revenue',period=period))
            self.assertEqual(result.value,100)
        self.assertEqual(sum(r['line_amount'] for r in shop.lines(shop.history())),100)
        self.assertEqual(execute(shop,dict(measure='revenue',period={'kind':'all_data'})).value,100)
        self.assertEqual(execute(shop,dict(measure='order_count',period={'kind':'all_data'})).value,1)

    def test_order_only_ledger_preserves_goods_subtotal(self):
        shop=Shop(dict(orders=[dict(order_id='a',order_date='2026-03-30',status='completed')],
                       lines=[dict(order_id='a',is_non_goods=True,goods_total=100,payable_total=125)]),as_of='2026-03-31')
        for kind in ('day','date_range'):
            p=dict(kind=kind,date='2026-03-30') if kind=='day' else dict(kind=kind,start='2026-03-30',end='2026-03-30')
            self.assertEqual(execute(shop,dict(measure='revenue',period=p)).value,100)
        shop=Shop(dict(orders=[dict(order_id='a',order_date='2026-03-30',status='completed',goods_total=100)],
                       lines=[dict(order_id='a',is_non_goods=True,goods_total=100),
                              dict(order_id='a',is_non_goods=True,goods_total=500)]),as_of='2026-03-31')
        self.assertEqual(execute(shop,dict(measure='revenue',period={'kind':'day','date':'2026-03-30'})).value,100)

    def test_longest_entities_ambiguity_and_existing_constraints(self):
        shop=Shop(dict(orders=[],products=[dict(product_id='a',name='Gas Petrolimex 12kg',category='Gas'),
                         dict(product_id='b',name='Gas Petrolimex 48kg',category='Gas'),
                         dict(product_id='c',name='Cá chiên',category='Chiên xào')]),as_of='2026-03-31')
        def spec(): return QuerySpec(measure='revenue',period={'kind':'this_month'})
        for text,dim,value in [('gas petrolimex 12kg hôm qua','product','a'),('nhóm chien xao tháng này','category','Chiên xào')]:
            s=spec(); self.assertEqual(entity_overrides(s,text,shop),[dim]);self.assertEqual(s.filters[0].value,value)
            self.assertEqual(entity_overrides(s,text,shop),[])
        shop=Shop(dict(orders=[],products=[dict(product_id='a',name='Cà phê'),dict(product_id='b',name='Ca phe')]),as_of='2026-03-31')
        with self.assertRaises(Ambiguous): entity_overrides(spec(),'ca phe hôm qua',shop)
        # Replay uses the same temporal corrections as live execution.
        sample=dict(id='s',question_id='q',source='synthetic',spec=dict(measure='order_count',period={'kind':'year','year':2025}))
        task=('shop',[sample],{'q':dict(question='hqua có bn đh',as_of_date='2026-03-31')},None,None,None)
        row=execute_shop(task,shop=shop)[0]
        self.assertEqual(row['spec']['period']['date'],'2026-03-30')
        self.assertEqual(row['nlu_changes'],['period'])
        # A syntactically valid model reply with a missing month must be corrected
        # before validating PeriodSpec; other invalid fields remain errors.
        sample['spec']['period']={'kind':'month','year':2026}
        task[2]['q']['question']='tháng 2 năm 2026 có bao nhiêu đơn'
        row=execute_shop(task,shop=shop)[0]
        self.assertTrue(row['spec_valid'])
        self.assertEqual(row['spec']['period']['month'],2)
        sample['spec']['measure']=None
        self.assertFalse(execute_shop(task,shop=shop)[0]['spec_valid'])

    def test_customer_and_staff_mentions_filter_sales(self):
        shop=Shop(dict(orders=[
            dict(order_id='a',order_date='2026-03-30',status='completed',customer_id='c1',
                 customer_name='Nguyễn Lan',staff_id='s1',staff_name='Trần Hùng'),
            dict(order_id='b',order_date='2026-03-30',status='completed',customer_id='c2',
                 customer_name='Lê Mai',staff_id='s2',staff_name='Phạm Hạnh')],
            lines=[dict(order_id='a',line_amount=100),dict(order_id='b',line_amount=200)]),as_of='2026-03-31')
        for text in ('khách nguyen lan mua tháng này','nhân viên tran hung tháng này'):
            spec=QuerySpec(measure='revenue',period={'kind':'this_month'})
            self.assertEqual(len(entity_overrides(spec,text,shop)),1)
            self.assertEqual(execute(shop,spec).value,100)


if __name__=='__main__': unittest.main()
