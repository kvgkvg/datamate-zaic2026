"""Hand-checked synthetic conventions are fixtures only, never runtime patches."""
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
import pandas as pd
from pydantic import ValidationError
from canon.profile import Profile, Conventions
from canon.builder import build, save_tables
from canon.conventions import local, joins, validate_references
from canon.profiler import prepare_stage, collect_stage, save_profile, load_profile
from engine import Shop, QuerySpec
from engine.conventions import rows_once, explode
from engine.measures import evaluate, other_tables, total
from engine.period import Period
from engine.errors import Unanswerable
from engine.query import EntityResolver
from pipeline.quality import measure_quality
from pipeline.vote import vote
from pipeline.calibrate import threshold_key


def profile(conventions=None):
    fields = ['order_id','order_date','product_name','qty','line_amount','customer_name','status']
    return Profile.model_validate(dict(shop='synthetic',tables=[dict(name='sale',role='sales',sources=[dict(name='source')])],
        mappings={'sale':dict(columns={'source':{f:dict(field=f,description=f) for f in fields}})},
        conventions=conventions or {}))


def frame():
    return pd.DataFrame([['A','2026-01-01','Alpha',2,40,'Customer','completed'],
                         ['A','2026-01-01','Beta',3,60,'Customer','completed']],
                        columns=list(profile().mappings['sale'].columns['source']))


class ConventionTests(unittest.TestCase):
    p = Period(date(2026,1,1),date(2026,1,1))

    def test_bounded_raw_samples_preserve_formats(self):
        from scripts.inventory import read_shop
        from openpyxl import Workbook
        import sqlite3
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'sample.csv').write_text('Identifier,Description\n001,First\n002,Second\n003,Third\n')
            workbook=Workbook();sheet=workbook.active
            for row in [['Identifier','Description'],['001','First'],['002','Second'],['003','Third']]:sheet.append(row)
            workbook.save(root/'sample.xlsx')
            with sqlite3.connect(root/'sample.sqlite') as db:
                db.execute('CREATE TABLE data (Identifier TEXT, Description TEXT)')
                db.executemany('INSERT INTO data VALUES (?,?)',[('001','First'),('002','Second'),('003','Third')])
            db.close()
            bounded=read_shop(root,max_rows=3);full=read_shop(root)
            for name,frame in bounded.items():
                self.assertLessEqual(len(frame),3)
                self.assertEqual(frame.iloc[0].tolist(),full[name].iloc[0].tolist())
                self.assertEqual(len(full[name]),3)

    def test_null_and_legacy_cache(self):
        self.assertEqual(Conventions.model_validate(None),Conventions())
        self.assertEqual(Conventions.model_validate({'grain':None,'row_kinds':None}),Conventions())
        nested=Conventions.model_validate({'grain':{'sale':{'line_amount':None}},'row_kinds':{'sale':None}})
        self.assertEqual(nested.grain,{'sale':{}})
        p=profile(); p.conventions=Conventions.model_validate(None)
        with tempfile.TemporaryDirectory() as d:
            save_profile(p,Path(d)/'p.json')
            self.assertEqual(load_profile(Path(d)/'p.json'),p)

    def test_key_required(self):
        with self.assertRaises(ValidationError):
            Conventions(grain={'sale':{'line_amount':{'grain':'order'}}})

    def test_references_and_regex(self):
        for conventions in [dict(grain={'unknown':{'line_amount':dict(grain='line')}}),
                            dict(row_kinds={'sale':[dict(kind='fee',patterns={'product_name':'['})]}),
                            dict(composite_columns={'sale':{'product_name':dict(pattern='(.*)',components=['one','two'])}})]:
            with self.assertRaises((ValueError, __import__('re').error)):
                validate_references(profile(),Conventions(**conventions))

    def test_order_grain_roundtrip_and_grouping(self):
        p=profile(dict(grain={'sale':{'line_amount':dict(grain='order',key=['order_id'])}}))
        f=frame(); f['line_amount']=100
        tables,diagnostics=build(p,{'source':f})
        with tempfile.TemporaryDirectory() as d:
            save_tables(tables,diagnostics,p,d)
            shop=Shop.load(d)
            self.assertEqual(evaluate('revenue',shop,self.p),100)
            self.assertEqual(evaluate('qty_sold_base',shop,self.p),5)
            from engine.vector import fast
            self.assertEqual(fast('revenue',shop,self.p,group_by=['customer_name']),{('Customer',):100})
            with self.assertRaises(Unanswerable):
                fast('revenue',shop,self.p,group_by=['product'])
            self.assertTrue(diagnostics['conventions'])

    def test_revenue_source_and_conflicts(self):
        row=dict(order_id='A',line_amount=20,payable_total=90,convention_grain={
            'payable_total':dict(grain='order',key=['order_id'],revenue=True)})
        from engine.conventions import revenue_rows
        self.assertEqual(total(revenue_rows([row,row]),'line_amount'),90)
        with self.assertRaises(Unanswerable):
            total([dict(row,convention_grain={'line_amount':dict(grain='order',key=['order_id'])}),
                   dict(row,line_amount=30,convention_grain={'line_amount':dict(grain='order',key=['order_id'])})],'line_amount')

    def test_header_and_line_metadata_combine(self):
        shop=Shop({'orders':[dict(order_id='A',order_date='2026-01-01',status='completed',payable_total=90,
            convention_grain={'payable_total':dict(grain='order',key=['order_id'],revenue=True)})],
            'lines':[dict(order_id='A',line_amount=20,qty_base=1,
                convention_grain={'qty_base':dict(grain='line')})]*2})
        self.assertEqual(evaluate('revenue',shop,self.p),90)
        self.assertEqual(evaluate('qty_sold_base',shop,self.p),2)
        self.assertIn('payable_total',shop.lines(self.p)[0]['convention_grain'])

    def test_line_grain_not_collapsed(self):
        rows=[dict(order_id='A',amount=10,convention_grain={'amount':dict(grain='line')})]*2
        self.assertEqual(total(rows,'amount'),20)

    def test_ledger_event_not_collapsed_and_missing_key(self):
        rows=[dict(ref='A',amount=10,convention_grain={'amount':dict(grain='ledger_event')})]*2
        self.assertEqual(total(rows,'amount'),20)
        with self.assertRaises(Unanswerable):
            rows_once([dict(amount=10,convention_grain={'amount':dict(grain='ticket',key=['missing'])})],'amount')

    def test_declared_amount_not_repaired_as_mapping_error(self):
        p=profile(dict(grain={'sale':{'line_amount':dict(grain='order',key=['order_id'])}}))
        from canon.profile import Column
        p.mappings['sale'].columns['source']['unit_price']=Column(field='unit_price',description='unit price')
        p.mappings['sale'].columns['source']['goods_total']=Column(field='goods_total',description='header total')
        f=frame().assign(line_amount=100,unit_price=20,goods_total=100)
        tables,_=build(p,{'source':f})
        self.assertEqual(tables['lines'].line_amount.tolist(),[100,100])
        self.assertEqual(evaluate('revenue',Shop(tables),self.p),100)

    def test_repeated_discount_not_multiplied_by_lines(self):
        from canon.derive import derive_line_amounts
        lines=pd.DataFrame([dict(order_id='A',qty=1,unit_price=20,line_discount=5,
            convention_grain={'line_discount':dict(grain='order',key=['order_id'])})]*2)
        derive_line_amounts(lines,pd.DataFrame([dict(order_id='A')]))
        self.assertTrue(lines.line_amount.isna().all())

    def test_invoice_inheritance_before_goods_and_fee_totals(self):
        c=dict(row_kinds={'sale':[
            dict(kind='adjustment',patterns={'product_name':'^Discount$'},inherit_key=['order_id'],inherit_fields=['order_date','customer_name']),
            dict(kind='fee',patterns={'product_name':'^Delivery$'},inherit_key=['order_id'],inherit_fields=['order_date','customer_name'])]})
        p=profile(c)
        f=frame()
        f.loc[2]=['A',None,'Discount',None,-10,None,'completed']
        f.loc[3]=['A',None,'Delivery',None,5,None,'completed']
        f=f.iloc[[2,0,1,3]].reset_index(drop=True)
        tables,d=build(p,{'source':f}); s=Shop(tables)
        self.assertEqual(evaluate('revenue',s,self.p),95)
        self.assertEqual(evaluate('qty_sold_base',s,self.p),5)
        self.assertEqual(tables['lines'].is_non_goods.sum(),2)
        self.assertTrue(tables['lines'].order_date.notna().all())
        self.assertTrue(tables['lines'].customer_name.eq('Customer').all())

    def test_adjustment_net_and_gross(self):
        for net,expected in [(True,100),(False,70)]:
            c=Conventions(adjustment_links=[dict(table='ledger',key=['ref'],amount_column='amount',target_table='sale',
                target_key=['order_id'],target_column='line_amount',already_net=net)])
            frames={'sale':frame().assign(line_amount=100),'ledger':pd.DataFrame([dict(ref='A',amount=10),dict(ref='A',amount=20)])}
            applied=[]; joins(frames,c,applied)
            self.assertEqual(frames['sale'].line_amount.tolist(),[expected,expected])
            self.assertEqual(len(applied),1)

    def test_alias_category_and_resolver(self):
        c=Conventions(alias_tables=[dict(table='aliases',alias_column='short',canonical_column='full',
            target_table='sale',join_column='product_name',category_column='kind')])
        f=frame(); f.loc[0,'product_name']='AX'
        fs={'sale':f,'aliases':pd.DataFrame([dict(short='AX',full='Alpha',kind='Category')])}
        applied=[]; joins(fs,c,applied)
        self.assertEqual(f.loc[0,'category'],'Category')
        s=Shop({'orders':[dict(order_id='A',order_date='2026-01-01',status='completed')],'lines':f})
        candidates=EntityResolver(s).candidates('product','AX')
        self.assertEqual(candidates[0].code,'Alpha')
        self.assertEqual(candidates[0].score,100)

    def test_ambiguous_alias(self):
        c=Conventions(alias_tables=[dict(table='aliases',alias_column='short',canonical_column='full',target_table='sale',join_column='product_name')])
        f=frame();f.loc[0,'product_name']='AX'
        joins({'sale':f,'aliases':pd.DataFrame([dict(short='AX',full='Alpha'),dict(short='AX',full='Beta')])},c,[])
        self.assertEqual(f.loc[0,'product_name'],'AX')

    def test_declared_alias_joins_unique_named_catalogue_identity(self):
        shop=Shop({'orders':[dict(order_id='A',order_date='2026-01-01',status='completed')],
            'products':[dict(product_id='P',name='Alpha')],
            'lines':[dict(order_id='A',product_name='Alpha',convention_aliases_product_name=['AX'],line_amount=10)]})
        self.assertEqual(shop.tables['lines'][0]['product_id'],'P')
        candidates=EntityResolver(shop).candidates('product','AX')
        self.assertEqual(candidates[0].code,'P')
        self.assertEqual(candidates[0].score,100)
        self.assertEqual(len(shop.products),1)

    def test_multivalue_count_preserves_ticket_money(self):
        rows=[dict(jobs='wash / repair',line_amount=100,convention_multi={'jobs':dict(separator='/',meaning='jobs',amount_allocation='unspecified')})]
        self.assertEqual(len(explode(rows,'jobs')),2)
        self.assertEqual(rows[0]['line_amount'],100)
        with self.assertRaises(Unanswerable): explode(rows,'jobs',money=True)
        rows[0]['convention_multi']['jobs']['amount_allocation']='equal'
        self.assertEqual([r['line_amount'] for r in explode(rows,'jobs',money=True)],[50,50])
        shop=Shop({'orders':[dict(order_id='A',order_date='2026-01-01',status='completed')],'other_jobs':rows})
        self.assertEqual(other_tables(shop,Period(self.p.start,self.p.end,kind='all_data'),table='other_jobs',field='jobs',date_field=None,aggregation='count'),2)

    def test_composite(self):
        c=Conventions(composite_columns={'sale':{'product_name':dict(pattern=r'^(.*?) / (.*)$',components=['model','plate'])}})
        f=frame();f.loc[0,'product_name']='Model / Plate'
        result=local(f,'sale',c,[])
        self.assertEqual(result.loc[0,'model'],'Model')
        self.assertEqual(result.loc[0,'plate'],'Plate')

    def test_return_and_furniture_rules(self):
        c=Conventions(row_kinds={'sale':[dict(kind='return',patterns={'product_name':'^Returned$'}),
            dict(kind='note-total-header',patterns={'product_name':'^Footer$'})]})
        f=frame();f.loc[0,'product_name']='Returned';f.loc[1,'product_name']='Footer'
        result=local(f,'sale',c,[])
        self.assertEqual(len(result),1)
        self.assertEqual(result.iloc[0]['status'],'returned')
        self.assertFalse(result.iloc[0]['is_non_goods'])

    def test_service_count_and_grouped_query(self):
        from engine import execute
        rows=[dict(order_id='A',jobs='wash / repair',line_amount=100,
            convention_multi={'jobs':dict(separator='/',meaning='jobs',amount_allocation='unspecified')})]
        shop=Shop({'orders':[dict(order_id='A',order_date='2026-01-01',status='completed')],'lines':rows})
        self.assertEqual(evaluate('service_count',shop,self.p,field='jobs'),2)
        result=execute(shop,dict(measure='service_count',period=dict(kind='all_data'),params=dict(field='jobs'),
            group_by=['jobs'],output=dict(type='table',columns=['jobs','service_count'])))
        self.assertEqual(sorted(result.value['rows']),[['repair',1],['wash',1]])
        self.assertEqual(evaluate('revenue',shop,self.p),100)

    def test_saved_provenance(self):
        from engine import execute
        p=profile(dict(grain={'sale':{'line_amount':dict(grain='order',key=['order_id'])}}))
        tables,d=build(p,{'source':frame().assign(line_amount=100)})
        with tempfile.TemporaryDirectory() as directory:
            save_tables(tables,d,p,directory)
            shop=Shop.load(directory)
            result=execute(shop,dict(measure='revenue',period=dict(kind='all_data')))
            self.assertTrue(result.evidence['convention_dependency'])
            self.assertEqual(result.evidence['conventions'][0]['convention'],'grain')

    def test_dependency_and_threshold(self):
        p=profile();tables,d=build(p,{'source':frame()})
        d['conventions']=[dict(table='sale',convention='grain',fields=['line_amount'])]
        shop=Shop(tables,metadata={'diagnostics':d,'profile':p.model_dump()})
        q=QuerySpec.model_validate(dict(measure='revenue',period={'kind':'all_data'}))
        self.assertTrue(measure_quality(shop,q)['convention_dependency'])
        self.assertEqual(threshold_key({'candidate':{'type':'number'},'features':{'convention_dependency':True}},'convention_dependency'),'number|convention=True')

    def test_f_stage_cached_collection(self):
        from scripts.inventory import load_inventory
        # Minimal inventory with real profiler structure; no production fixtures.
        inv=dict(split='train',readme='line_amount repeats under its order_id.',sources=[dict(name='source',n_rows=2,columns=['order_id'],
            column_stats={'order_id':dict(guessed_kind='text',n_distinct=1,examples=['A'])})])
        p=profile()
        with tempfile.TemporaryDirectory() as d:
            prepare_stage('F',{'synthetic':inv},{'synthetic':p},d,frames={'synthetic':{'source':frame()}})
            requests=[json.loads(line) for line in (Path(d)/'requests.jsonl').read_text().splitlines()]
            self.assertIn('extra_names',json.loads(requests[0]['messages'][1]['content']))
            self.assertEqual(json.loads(requests[0]['messages'][1]['content'])['sample_rows']['source'][0]['order_id'],'A')
            response=[dict(id=r['id'],choices=[json.dumps({'grain':{'sale':{'line_amount':dict(grain='order',key=['order_id'],evidence='line_amount repeats under its order_id.')}}})]*r['n']) for r in requests]
            (Path(d)/'responses.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in response))
            from unittest.mock import patch
            with patch('canon.profiler.read_shop',return_value={'source':frame().assign(line_amount=100)}):
                updated=collect_stage(Path(d)/'requests.jsonl',Path(d)/'responses.jsonl',{'synthetic':p},{'synthetic':inv})
            self.assertEqual(updated['synthetic'].conventions.grain['sale']['line_amount'].grain,'order')
            self.assertFalse(p.conventions.grain)
