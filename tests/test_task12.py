"""Label-free regressions for stored derivation and strict repairs."""
import unittest
from datetime import date
import pandas as pd
from canon.derive import derive_line_amounts
from canon.builder import build
from canon.profile import Profile
from engine import Shop, execute, Result, EntityResolver, Ambiguous
from engine.repair import repair_spec
from engine.query import QuerySpec
from engine.measures import select
from engine.vector import filtered


class Task12Tests(unittest.TestCase):
    def test_annotation_in_any_raw_column_but_not_a_real_sale(self):
        fields=dict(ID='order_id',Date='order_date',Item='product_name',Qty='qty',Price='unit_price',Note='note',Unit='unit')
        p=Profile.model_validate(dict(shop='synthetic',tables=[dict(name='s',role='sales',sources=[dict(name='s')])],
            mappings={'s':dict(columns={'s':{k:dict(field=v,description=k) for k,v in fields.items()}})}))
        raw=pd.DataFrame([['a','2026-01-01','Tea',1,10,None,None],
            [None,None,None,None,None,'Ghi chú: số liệu ghi tay',None],
            [None,None,None,None,None,None,'Ghi chú: tiền tính bằng đồng'],
            ['b','2026-01-02','Note: custom item',1,20,'Note: valid sale',None]],columns=list(fields))
        tables,diagnostics=build(p,{'s':raw})
        self.assertEqual(len(tables['lines']),2)
        self.assertEqual(tables['lines'].line_amount.tolist(),[10,20])
        self.assertEqual(sum(r.get('annotation_rows',0) for r in diagnostics['parse']),2)

    def test_amount_precedence_and_multiline_missing(self):
        lines=pd.DataFrame([dict(order_id='a',qty=2,unit_price=10,line_discount=3,line_amount=None),
                            dict(order_id='b',line_amount=None),dict(order_id='c',line_amount=None),
                            dict(order_id='c',line_amount=None),dict(order_id='d',line_amount=7)])
        orders=pd.DataFrame([dict(order_id=k,goods_total=100,payable_total=90) for k in 'abcd'])
        proof=derive_line_amounts(lines,orders)
        self.assertEqual(lines.line_amount.iloc[:2].tolist(),[17,100])
        self.assertTrue(lines.line_amount.iloc[2:4].isna().all())
        self.assertEqual(lines.line_amount.iloc[4],7)
        self.assertEqual(proof['line_amount_missing'],2)

    def test_builder_raw_summary_extra_and_timestamp(self):
        fields=dict(ID='order_id',Date='order_date',Item='product_name',Qty='qty',Price='unit_price',Amount='line_amount',Memo='extra')
        p=Profile.model_validate(dict(shop='synthetic',tables=[dict(name='s',role='sales',sources=[dict(name='s')])],
          mappings={'s':dict(columns={'s':{k:dict(field=v,description=k) for k,v in fields.items()}})}))
        tables,proof=build(p,{'s':pd.DataFrame([['a','2026-01-01 11:20:00','Tea',2,10,None,None],
                [None,None,None,None,None,20,'Tổng ngày 01/01'],
                [None,None,None,None,None,20,'Tổng tháng 01/2026'],
                [None,None,None,None,None,20,'tổng 01/01']],columns=list(fields))})
        self.assertEqual(len(tables['lines']),1)
        self.assertEqual(tables['lines'].line_amount.iloc[0],20)
        self.assertEqual(tables['orders'].order_ts.iloc[0].hour,11)
        self.assertEqual(proof['embedded_totals'][0]['value'],20)
        self.assertEqual([r['scope'] for r in proof['embedded_totals']],['day','month','day'])

    def test_shared_detail_column_aggregates_order_header(self):
        fields=dict(ID='order_id',Date='order_date',Item='product_name',Qty='qty',Price='unit_price',Amount='line_amount')
        mappings={'l':dict(columns={'raw':{k:dict(field=v,description=k) for k,v in fields.items()}}),
                  'o':dict(columns={'raw':{k:dict(field=v,description=k) for k,v in dict(ID='order_id',Date='order_date',Amount='payable_total').items()}})}
        p=Profile.model_validate(dict(shop='synthetic',tables=[dict(name='l',role='lines',sources=[dict(name='raw')]),
             dict(name='o',role='orders',sources=[dict(name='raw')])],mappings=mappings))
        raw=pd.DataFrame([['a','2026-01-01','Tea',2,10,20],['a','2026-01-01','Cake',1,30,30]],columns=list(fields))
        tables,proof=build(p,{'raw':raw})
        self.assertEqual(tables['orders'].payable_total.iloc[0],50)
        self.assertGreater(proof['repaired_detail_headers'],0)

    def test_returns_and_cancellations_keep_signed_measures(self):
        lines=pd.DataFrame([dict(order_id='r',qty=-2,unit_price=10),dict(order_id='c',qty=1,unit_price=30)])
        orders=pd.DataFrame([dict(order_id='r',status='returned'),dict(order_id='c',status='cancelled')])
        derive_line_amounts(lines,orders)
        self.assertEqual(lines.line_amount.tolist(),[-20,30])

    def test_malformed_threshold_abstains(self):
        from engine.period import Comparator
        from engine.errors import Abstain
        with self.assertRaises(Abstain):Comparator.ge.test('Product name',10)
        with self.assertRaises(Abstain):filtered(pd.DataFrame([dict(order_id='ORD1')]),[dict(dim='order_id',op='ge',value=4)])

    def test_period_repairs_nested_and_comparison(self):
        p=dict(kind='month',year=2026,month=2,end='2026-02-29')
        raw=dict(measure='revenue',period=dict(kind='hour',hour=9,within=p),compare_period=dict(kind='date_range',start='2026-02-01',end='2026-02-29'))
        repaired,changes=repair_spec(raw);q=QuerySpec.model_validate(repaired)
        self.assertEqual(q.compare_period.end,date(2026,2,28));self.assertIsNone(q.period.within.end)
        self.assertTrue(changes)
        with self.assertRaises(ValueError):QuerySpec.model_validate(repair_spec(dict(measure='revenue',period=dict(kind='day',date='2026-02-29')))[0])
        with self.assertRaises(ValueError):QuerySpec.model_validate(repair_spec(dict(measure='revenue',period=dict(kind='shift')))[0])

    def test_dates_at_load_and_filter_parity(self):
        shop=Shop(dict(orders=[dict(order_id='a',order_date='2026-01-01',status='completed')],lines=[dict(order_id='a',line_amount=20)]))
        self.assertEqual(shop.tables['orders'][0]['order_date'],date(2026,1,1))
        f=[dict(dim='order_date',op='ge',value='2026-01-01')]
        self.assertEqual(len(select(shop.tables['orders'],f)),1)
        self.assertEqual(len(filtered(pd.DataFrame(shop.tables['orders']),f)),1)
        answer=execute(shop,dict(measure='revenue',period=dict(kind='all_data'),filters=f))
        self.assertIsInstance(answer,Result);self.assertEqual(answer.value,20)
        bad=execute(shop,dict(measure='revenue',period=dict(kind='all_data'),filters=[dict(dim='order_date',op='gt',value=2026)]))
        self.assertEqual(bad.type,'abstain')

    def test_legacy_numeric_and_single_payable_fallback(self):
        shop=Shop(dict(orders=[dict(order_id='a',order_date='2026-01-01',status='completed',payable_total='25')],
                       lines=[dict(order_id='a')]))
        answer=execute(shop,dict(measure='revenue',period=dict(kind='all_data')))
        self.assertIsInstance(answer,Result);self.assertEqual(answer.value,25)
        self.assertEqual(shop.metadata['derivations']['line_amount=single_order.payable_total'],1)

    def test_consistency_does_not_count_incomplete_sums_as_matches(self):
        from scripts.task12_audit import consistency
        tables=dict(orders=pd.DataFrame([dict(order_id='a',goods_total=10),dict(order_id='b',goods_total=20)]),
                    lines=pd.DataFrame([dict(order_id='a',line_amount=10),dict(order_id='b',line_amount=20),dict(order_id='b',line_amount=None)]))
        check=consistency(tables)['goods_total']
        self.assertEqual(check['compared'],1);self.assertEqual(check['excluded_incomplete'],1)

    def test_untyped_payment_summary_reports_all_candidates(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from scripts.task12_audit import summary_checks
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'artifacts/profiles').mkdir(parents=True)
            (root/'artifacts/profiles/s.json').write_text(json.dumps(dict(tables=[dict(name='summary',role='other:cash')],
                mappings=dict(summary=dict(columns=dict(raw=dict(Total=dict(field='extra',kind='money',semantic='payment'))))))))
            tables=dict(payments=pd.DataFrame([dict(pay_date='2026-01-01',amount=30,method='cash'),dict(pay_date='2026-01-01',amount=-5,method='cash')]),
                        **{'other:summary':pd.DataFrame([dict(date='2026-01-01',x_total='25')])})
            with patch('scripts.task12_audit.ROOT',root): checks=summary_checks('s',tables)
        self.assertEqual(len(checks),3)
        self.assertEqual(next(c for c in checks if c['sign']=='net')['mismatch'],0)
        self.assertEqual(next(c for c in checks if c['sign']=='positive')['mismatch'],1)

    def test_footer_scope_uses_month_sum_not_last_day(self):
        from scripts.task12_scoped_totals import compare
        values={('s','2026-01-01','line_amount'):10,('s','2026-01-02','line_amount'):20}
        refs=[dict(source='s',date='2026-01-02',field='line_amount',value=30,scope='month'),
              dict(source='s',date='2026-01-02',field='line_amount',value=20,scope='day'),
              dict(source='s',date=None,field='line_amount',value=30,scope='unknown')]
        checks=compare(refs,values)
        self.assertEqual(checks['compared'],2);self.assertEqual(checks.get('mismatch',0),0)
        self.assertEqual(checks['unknown_references'],1)

    def test_overlapping_export_membership_survives_header_dedup(self):
        from scripts.task12_scoped_totals import scoped_values, compare
        tables=dict(orders=pd.DataFrame([dict(order_id='a',order_date='2026-01-01',source='first'),
                                        dict(order_id='b',order_date='2026-01-01',source='second'),
                                        dict(order_id='c',order_date='2026-01-01',source='unrelated')]),
                    lines=pd.DataFrame([dict(order_id='a',line_amount=10),dict(order_id='b',line_amount=20),dict(order_id='c',line_amount=90)]))
        values=scoped_values(tables,dict(first={'a'},second={'a','b'}))
        self.assertEqual(values['second','2026-01-01','line_amount'],30)
        check=compare([dict(source='second',date='2026-01-01',field='line_amount',value=30,scope='day')],values)
        self.assertEqual(check.get('mismatch',0),0)

    def test_calendar_footer_spans_declared_export_partitions(self):
        from scripts.task12_scoped_totals import logical_values
        tables=dict(orders=pd.DataFrame([dict(order_id='a',order_date='2026-01-01',source='first'),
                                        dict(order_id='b',order_date='2026-01-01',source='second'),
                                        dict(order_id='c',order_date='2026-01-01',source='other')]),
                    lines=pd.DataFrame([dict(order_id='a',line_amount=10),dict(order_id='b',line_amount=20),dict(order_id='c',line_amount=90)]))
        profile=dict(tables=[dict(role='lines',sources=[dict(name='first'),dict(name='second')]),dict(role='lines',sources=[dict(name='other')])])
        refs=[dict(source='second',scope='day')]
        values=logical_values(tables,profile,refs)
        self.assertEqual(values['second','2026-01-01','line_amount'],30)

    def test_category_group_keeps_filter_and_ambiguity(self):
        shop=Shop(dict(orders=[dict(order_id='o',order_date='2026-01-01')],products=[dict(product_id='a',name='Tea A',category='Trà'),dict(product_id='b',name='Tea B',category='Trà')]))
        resolver=EntityResolver(shop)
        self.assertEqual(resolver.resolve_filter('product','nhóm hàng tra')[0],'category')
        with self.assertRaises(Ambiguous):resolver.resolve_filter('product','Tea')


if __name__=='__main__':unittest.main()
