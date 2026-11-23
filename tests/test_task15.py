import unittest
import pandas as pd
from canon.money import parse_money_column
from canon.profile import Profile
from canon.repair import repair_profile
from canon.builder import build, _conversion_factors
from pipeline.calibrate import threshold_key
from pipeline.quality import measure_quality
from engine import Shop, QuerySpec


def fixture(role='sales'):
    cols = {'id':'order_id','Ngày':'order_date','Số lượng':'qty','Tên hàng hóa':'product_name',
            'Đơn giá':'unit_price','Thành tiền':'line_amount'}
    return Profile.model_validate(dict(shop='synthetic', tables=[dict(name='sale',role=role,sources=[dict(name='sale')])],
        mappings={'sale':dict(columns={'sale':{c:dict(field=f,description=c) for c,f in cols.items()}})}))


class Task15Tests(unittest.TestCase):
    def test_mixed_money(self):
        values=pd.Series(['35.000đ']*5+['35000.0','35,5k','1.234,50'])
        parsed,_=parse_money_column(values)
        self.assertEqual(parsed.tolist(),[35000.]*6+[35500.,1234.5])

    def test_itemized_orders(self):
        p=fixture('orders')
        for cols in p.mappings['sale'].columns.values():
            for c in ('Số lượng','Tên hàng hóa','Đơn giá'): cols[c].field='extra'
            cols['Thành tiền'].field='goods_total'
        frames={'sale':pd.DataFrame([['o','2026-01-01',2,'Item',10,20],['o','2026-01-01',3,'Other',10,30]],columns=list(p.mappings['sale'].columns['sale']))}
        tables,d=build(p,frames)
        self.assertEqual(tables['lines'].qty_base.tolist(),[2.,3.])
        self.assertEqual(tables['lines'].line_amount.sum(),50)
        self.assertTrue(d['profile_repairs'])
        self.assertEqual(p.tables[0].role,'orders')

    def test_non_order_fill_down_does_not_drop_table(self):
        p=fixture()
        from canon.profile import LogicalTable,Mapping,Rules
        p.tables.append(LogicalTable(name='catalog',role='products',sources=[dict(name='catalog')]))
        p.mappings['catalog']=Mapping(columns={'catalog':{'code':dict(field='product_id',description='code'),'barcode':dict(field='product_id',description='optional barcode')}})
        p.rules['catalog']=Rules(fill_down=['order_id'])
        tables,d=build(p,{'sale':pd.DataFrame([['o','2026-01-01',1,'Item',10,10]],columns=list(p.mappings['sale'].columns['sale'])),'catalog':pd.DataFrame({'barcode':[None],'code':['p']})})
        self.assertEqual(tables['products'].product_id.tolist(),['p'])
        self.assertFalse(any(w['kind']=='skipped_table' for w in d['warnings']))

    def test_conversion_orientation_and_chain(self):
        p=Profile.model_validate(dict(shop='synthetic',tables=[dict(name='conv',role='unit_conversions',sources=[dict(name='conv')])],
            mappings={'conv':dict(columns={'conv':{'Tên sản phẩm':dict(field='product',description='file chỉ có mặt hàng có đơn vị lớn'),'Đơn vị cơ bản':dict(field='unit',description='base'),'Đơn vị quy đổi':dict(field='parent_unit',description='đơn vị lớn')}})},units=dict(chained=True)))
        fixed,_=repair_profile(p)
        self.assertEqual(fixed.mappings['conv'].columns['conv']['Đơn vị quy đổi'].field,'unit')
        f=_conversion_factors(fixed,{'unit_conversions':pd.DataFrame([dict(product='Medicine',unit='box',parent_unit='blister',factor_to_base=10),dict(product='Medicine',unit='blister',parent_unit='pill',factor_to_base=12)])})
        self.assertEqual(f[('medicine','box')],120)
        self.assertEqual(f[('medicine','blister')],12)

    def test_stock_uses_name_or_category_conversion_for_code(self):
        from engine.measures import stock_in_big_units
        from engine.period import Period
        from datetime import date
        for conversion_key in ('Medicine','medication'):
            shop=Shop({'orders':[dict(order_id='o',order_date='2026-01-01',status='completed')],
                'products':[dict(product_id='P',name='Medicine',category='medication',base_unit='pill')],
                'stock':[dict(product='P',as_of='2026-01-01',qty_base=257)],
                'unit_conversions':[dict(product=conversion_key,unit='box',factor_to_base=120)]})
            self.assertEqual(stock_in_big_units(shop,Period(date(2026,1,1),date(2026,1,1)),unit='box'),[2,17])

    def test_separate_recorded_clock(self):
        from canon.profile import Column
        p=fixture()
        p.mappings['sale'].columns['sale']['Giờ']=Column(field='extra',description='order clock')
        f=pd.DataFrame([['o','2026-01-01',1,'Item',10,10,'14:30']],columns=list(p.mappings['sale'].columns['sale']))
        tables,_=build(p,{'sale':f})
        self.assertEqual(str(tables['orders'].order_ts.iloc[0]),'2026-01-01 14:30:00')

    def test_explicit_readme_equations(self):
        from canon.repair import documented_conversions
        rows=documented_conversions('- Item: 1 box = 10 blister\n- Item: 1 blister = 12 pill\n- Item 5kg: descriptive packaging only')
        self.assertEqual({c.unit:c.factor_to_base for c in rows},{'box':120,'blister':12,'pill':1})
        p=Profile(shop='synthetic',units=dict(conversions=[dict(product='Item',unit='box',factor_to_base=1)]))
        fixed,changes=repair_profile(p,'- Item: 1 box = 10 pill')
        self.assertEqual({c.unit:c.factor_to_base for c in fixed.units.conversions},{'box':10,'pill':1})
        self.assertTrue(changes)
        self.assertEqual(documented_conversions('- Item: 1 box = 10 box'),[])

    def test_retained_parse_metrics(self):
        p=fixture()
        frames={'sale':pd.DataFrame([['o','2026-01-01',1,'Item',10,10],['id','Ngày','Số lượng','Tên hàng hóa','Đơn giá','Thành tiền']],columns=list(p.mappings['sale'].columns['sale']))}
        _,d=build(p,frames)
        date=next(m for m in d['parse'] if m.get('field')=='order_date')
        self.assertEqual(date['total']-date['parsed'],1)
        self.assertEqual(date['retained_failed'],0)

    def test_total_label_in_parsed_date_column(self):
        p=fixture()
        f=pd.DataFrame([['o','2026-01-01',1,'Item',10,10],
                        [None,'Tổng cộng',None,None,None,10]],columns=list(p.mappings['sale'].columns['sale']))
        tables,d=build(p,{'sale':f})
        self.assertEqual(len(tables['lines']),1)
        metric=next(m for m in d['parse'] if m.get('field')=='order_date')
        self.assertEqual(metric['retained_failed'],0)

    def test_existing_detail_table_prevents_double_sales(self):
        from canon.profile import LogicalTable
        p=fixture('orders')
        for cols in p.mappings['sale'].columns.values():
            for c in ('Số lượng','Tên hàng hóa','Đơn giá'): cols[c].field='extra'
            cols['Thành tiền'].field='goods_total'
        detail=fixture('lines')
        p.tables.append(LogicalTable(name='detail',role='lines',sources=[dict(name='detail')]))
        p.mappings['detail']=detail.mappings['sale'].model_copy(deep=True)
        p.mappings['detail'].columns={'detail':p.mappings['detail'].columns['sale']}
        f=pd.DataFrame([['o','2026-01-01',2,'Item',10,20],['o','2026-01-01',3,'Other',10,30]],columns=list(p.mappings['sale'].columns['sale']))
        tables,_=build(p,{'sale':f,'detail':f.copy()})
        self.assertEqual(len(tables['lines']),2)
        self.assertEqual(tables['lines'].qty_base.sum(),5)
        fixed,_=repair_profile(p)
        self.assertEqual(fixed.tables[0].role,'orders')

    def test_product_key_uses_unique_line_reference_coverage(self):
        from canon.builder import _repair_product_key
        p=Profile.model_validate(dict(shop='synthetic',tables=[dict(name='master',role='products',sources=[dict(name='master')])],
            mappings={'master':dict(columns={'master':{'barcode':dict(field='product_id',description='barcode'),'sku':dict(field='product_id',description='SKU')}})}))
        tables={'products':pd.DataFrame({'product_id':['B1','B2'],'x_sku':['P1','P2']}),
                'lines':pd.DataFrame({'product_id':['P1','P2','P1']})}
        repairs=_repair_product_key(p,tables)
        self.assertEqual(tables['products'].product_id.tolist(),['P1','P2'])
        self.assertEqual(tables['products'].x_original_product_id.tolist(),['B1','B2'])
        self.assertEqual(repairs[0]['matched_after'],2)
        self.assertEqual(_repair_product_key(p,tables),[])
        tables['products']=pd.DataFrame({'product_id':['B1','B2'],'x_sku':['P1','P1']})
        self.assertEqual(_repair_product_key(p,tables),[])

    def test_conversion_field_dependency(self):
        shop=Shop({'orders':[dict(order_id='o',order_date='2026-01-01',status='completed')],
                   'stock':[dict(product='P',as_of='2026-01-01',qty_base=10)],
                   'unit_conversions':[dict(product='P',unit='box',factor_to_base=None)]})
        q=QuerySpec.model_validate(dict(measure='stock_in_big_units',period=dict(kind='all_data'),output=dict(type='list')))
        quality=measure_quality(shop,q)
        self.assertTrue(quality['dependency_quality_failed'])
        self.assertIn('unit_conversions.factor_to_base',quality['quality_dependencies'])

    def test_dependency_feature(self):
        shop=Shop({'orders':[dict(order_id='o',order_date='2026-01-01',status='completed')], 'lines':[dict(order_id='o',product_name='Item',line_amount=None)]})
        q=QuerySpec.model_validate(dict(measure='revenue',period=dict(kind='all_data'),output=dict(type='number')))
        self.assertTrue(measure_quality(shop,q)['dependency_quality_failed'])
        self.assertIn('dependency=True',threshold_key(dict(candidate={'type':'number'},features=measure_quality(shop,q)),'type_dependency'))


if __name__=='__main__':unittest.main()
