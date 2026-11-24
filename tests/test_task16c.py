"""Synthetic evidence/data gate regressions; no evaluation data or models."""
import json
from unittest.mock import patch
import tempfile
from pathlib import Path
import unittest
import pandas as pd

from canon.profile import Profile, Conventions
from canon.evidence import verify_span, data_reason
from canon.convention_io import collect_sample, request_schema
from canon.conventions import local
from canon.builder import build
from canon.validate import validate
from tests.test_task16b import profile, context, wire, schema_accepts


class EvidenceGateTests(unittest.TestCase):
    def setUp(self):
        self.p=profile()
        self.frame=pd.DataFrame(dict(order_id=['A','A','B','B'],product_name=['a','b','a','b'],
                                     qty=[1,2,1,2],line_amount=[20,20,30,30],x_tasks=['one;two']*4))
        self.frames={'sales':self.frame}

    def test_evidence_required_and_normalized_verbatim(self):
        entry=dict(key=['order_id'],evidence='Ticket ID   Money')
        verify_span(self.p,'grain','sales','line_amount',entry,'Rule: Ticket ID Money repeats.')
        for span in ['', 'Ticket Money', 'Money']:
            with self.assertRaises(ValueError):
                verify_span(self.p,'grain','sales','line_amount',dict(entry,evidence=span),'Ticket ID Money repeats.')
        data=wire(); del data['grain'][0]['evidence']
        self.assertFalse(schema_accepts(data,request_schema(context(self.p))))

    def test_missing_evidence_rejected_before_data_is_loaded(self):
        def forbidden(): raise AssertionError('data must not be loaded')
        decisions=[]
        with self.assertRaises(ValueError):
            collect_sample({'grain':{'sales':{'line_amount':dict(grain='order',key=['order_id'])}}},self.p,
                           readme='Ticket ID Money',frames=forbidden,decisions=decisions)
        self.assertFalse(decisions[0]['accepted'])
        self.assertIn('verbatim',decisions[0]['reason'])

    def test_destructive_row_rule_and_small_real_header(self):
        entry=dict(kind='note-total-header',patterns={'product_name':'^a$'})
        with self.assertRaisesRegex(ValueError,'destructive'):
            data_reason('row_kinds','sales',None,entry,self.frames,self.p)
        unrelated=dict(entry,evidence='The a rows are regular sales. Header rows are not goods.')
        with self.assertRaisesRegex(ValueError,'destructive'):
            data_reason('row_kinds','sales',None,unrelated,self.frames,self.p)
        explicit=dict(entry,evidence='The a rows are not goods')
        self.assertIn('verified',data_reason('row_kinds','sales',None,explicit,self.frames,self.p))
        rows=pd.concat([self.frame]*25,ignore_index=True)
        rows.loc[len(rows)]=['Z','Header',None,None,None]
        good=dict(kind='note-total-header',patterns={'product_name':'^Header$'})
        self.assertIn('verified',data_reason('row_kinds','sales',None,good,{'sales':rows},self.p))
        rows.loc[100,'qty']=1;rows.loc[100,'line_amount']=10
        with self.assertRaises(ValueError):data_reason('row_kinds','sales',None,good,{'sales':rows},self.p)

    def test_grain_requires_identifier_repetition_and_consistency(self):
        entry=dict(grain='order',key=['order_id'])
        self.assertIn('constant',data_reason('grain','sales','line_amount',entry,self.frames,self.p))
        for bad in [dict(entry,key=['order_id','qty']),dict(entry,grain='line')]:
            with self.assertRaises(ValueError):data_reason('grain','sales','line_amount',bad,self.frames,self.p)
        self.frame.loc[0,'line_amount']=1
        with self.assertRaises(ValueError):data_reason('grain','sales','line_amount',entry,self.frames,self.p)

    def test_composite_and_multi_value_coverage_and_urls(self):
        multi=dict(separator=';',meaning='jobs')
        self.assertIn('coverage',data_reason('multi_value_columns','sales','x_tasks',multi,self.frames,self.p))
        self.frame['x_tasks']=['https://a;https://b']*4
        with self.assertRaisesRegex(ValueError,'URL'):data_reason('multi_value_columns','sales','x_tasks',multi,self.frames,self.p)
        self.frame['x_tasks']=['a/1','b/2','c/3','d/4']
        composite=dict(pattern=r'^(.+)/(.+)$',components=['base','size'])
        self.assertIn('coverage',data_reason('composite_columns','sales','x_tasks',composite,self.frames,self.p))
        self.frame['x_tasks']=['a/1']*4
        with self.assertRaisesRegex(ValueError,'literal'):data_reason('composite_columns','sales','x_tasks',composite,self.frames,self.p)
        self.frame['x_tasks']=['no split']*4
        with self.assertRaisesRegex(ValueError,'coverage'):data_reason('multi_value_columns','sales','x_tasks',multi,self.frames,self.p)

    def test_adjustment_needs_independent_arithmetic(self):
        self.frames['adjustments']=pd.DataFrame(dict(order_id=['A','B'],amount=[2,3]))
        entry=dict(table='adjustments',key=['order_id'],amount_column='amount',target_table='sales',target_key=['order_id'],target_column='line_amount',already_net=True,operation='subtract')
        with self.assertRaisesRegex(ValueError,'independent'):data_reason('adjustment_links','adjustments',None,entry,self.frames,self.p)
        self.frame['goods_total']=[22,22,33,33]
        self.assertIn('consistency',data_reason('adjustment_links','adjustments',None,entry,self.frames,self.p))
        self_link=dict(entry,table='sales',amount_column='line_amount')
        with self.assertRaisesRegex(ValueError,'self-adjustment'):
            data_reason('adjustment_links','sales',None,self_link,self.frames,self.p)
        self.frame['payable_total']=self.frame['line_amount']
        gross_link=dict(entry,target_column='goods_total',already_net=False)
        self.assertIn('consistency',data_reason('adjustment_links','adjustments',None,gross_link,self.frames,self.p))
        self.frame.loc[0,'line_amount']=99
        with self.assertRaisesRegex(ValueError,'consistency'):data_reason('adjustment_links','adjustments',None,entry,self.frames,self.p)

    def test_entry_salvage_records_both_decisions(self):
        decisions=[]
        data={'grain':{'sales':{'line_amount':dict(grain='order',key=['order_id']),
                                'qty':dict(grain='order',key=['order_id'])}}}
        # qty is not mapped in this fixture; invalid references reject independently.
        out,rejected=collect_sample(data,self.p,frames=self.frames,decisions=decisions)
        self.assertTrue(out['grain']['sales']['line_amount'])
        self.assertEqual([d['accepted'] for d in decisions],[True,False])

    def test_unmatched_rows_keep_legacy_nongoods_inference(self):
        from tests.test_task16 import profile as runtime_profile, frame
        p=runtime_profile({'row_kinds':{'sale':[dict(kind='fee',patterns={'product_name':'^Delivery$'})]}})
        f=frame();f.loc[2]=['A',None,'Voucher',None,-10,None,'completed']
        f=pd.concat([f,f.iloc[[0]]],ignore_index=True)
        p.units.quantities_are_base=True
        tables,diag=build(p,{'source':f})
        self.assertEqual(diag['duplicate_lines_removed'],1)
        self.assertEqual(len(tables['lines']),3)
        report=validate(p,tables,diag)
        self.assertTrue(next(c for c in report['checks'] if c['name']=='qty_base_availability')['passed'])
        voucher=tables['lines'].loc[tables['lines'].product_name.eq('Voucher')]
        self.assertTrue(voucher.is_non_goods.all())
        self.assertFalse(tables['lines'].loc[tables['lines'].qty.notna()].is_non_goods.any())


    def test_collector_integrates_real_gates_and_cloud_cap(self):
        from canon.profiler import collect_stage, requests_for
        from llm.batch import write_jsonl
        c=context(self.p);c['readme']='Ticket Money repeats.'
        requests=list(requests_for('synthetic','F','',c))
        entry=dict(table='sales',column='line_amount',grain='order',key_columns=['order_id'],revenue=False,evidence=c['readme'])
        data={'grain':[entry]}
        inventory=dict(readme=c['readme'],split='train',sources=[dict(n_rows=4)])
        raw=pd.DataFrame(dict(Ticket=['A','A','B','B'],Item=['a','b','a','b'],Money=['20','20','30','30'],Tasks=['one;two']*4))
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);write_jsonl(root/'requests.jsonl',requests)
            write_jsonl(root/'responses.jsonl',[dict(id=r['id'],choices=[json.dumps(data)]*r['n']) for r in requests])
            with patch('canon.profiler.read_shop',return_value={'export':raw}) as loader:
                result=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':self.p},{'synthetic':inventory})['synthetic']
                self.assertTrue(result.conventions.grain)
                self.assertTrue(any(v['accepted'] for v in result.convention_decisions))
                self.assertEqual(loader.call_count,1)
            inventory['sources'][0]['n_rows']=300001
            with patch('canon.profiler.read_shop',side_effect=AssertionError('large local read')):
                result=collect_stage(root/'requests.jsonl',root/'responses.jsonl',{'synthetic':self.p},{'synthetic':inventory})['synthetic']
                self.assertFalse(result.conventions.grain)
                self.assertTrue(any('cloud' in v['reason'] for v in result.convention_decisions))

    def test_literal_alternation_is_not_a_composite_field(self):
        self.frame['x_tasks']=['foo','bar','baz','foo']
        with self.assertRaisesRegex(ValueError,'literal'):
            data_reason('composite_columns','sales','x_tasks',dict(pattern='^(foo|bar|baz)$',components=['part']),self.frames,self.p)


    def test_experiment_memoization_preserves_full_execution_records(self):
        from scripts.task16c_experiment import execute_memoized, deduplicate_specs
        from pipeline.run import execute_shop
        from tests.test_task16 import profile as runtime_profile, frame
        from engine import Shop
        tables,_=build(runtime_profile(),{'source':frame()})
        shop=Shop(tables)
        questions={'q':dict(id='q',business_id='synthetic',question='How many orders?',as_of_date='2026-01-01')}
        rows=[dict(id=str(i),question_id='q',source='sample'+str(i),spec=dict(measure='order_count',period=dict(kind='all_data'),params=dict(reason=str(i),capability_measure='order_count'))) for i in range(3)]
        task=('synthetic',rows,questions,'','',None)
        expected=execute_shop(task,shop=shop)
        with patch('scripts.task16c_experiment.isolated_shop',side_effect=lambda task:execute_shop(task,shop=shop)):
            actual,calls=execute_memoized(task)
        self.assertEqual(actual,expected)
        self.assertEqual(calls,1)
        rows[1]['spec']['measure']='unanswerable';rows[2]['spec']['measure']='unanswerable'
        rows[2]['spec']['params']['capability_measure']='revenue'
        self.assertEqual(len(deduplicate_specs(rows,questions)[0]),3)


    def test_isolated_layout_preserves_readme_stock_date_recovery(self):
        from scripts.task16c_experiment import ensure_inventory_link
        from pipeline.run import load_shop
        from canon.builder import save_tables
        from tests.test_task16 import profile as runtime_profile, frame
        from datetime import date
        p=runtime_profile();p.date_range.last='2026-01-01'
        tables,diag=build(p,{'source':frame()})
        tables['stock']=pd.DataFrame([dict(product_id='P',qty_base=2,as_of=None)])
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'source_inventory';source.mkdir()
            (source/'synthetic.json').write_text(json.dumps(dict(sources=[],readme='Tồn cuối ngày cuối có dữ liệu')))
            experiment=root/'experiment';ensure_inventory_link(experiment,source)
            profiles=experiment/'profiles_trial';profiles.mkdir()
            (profiles/'synthetic.json').write_text(p.model_dump_json())
            save_tables(tables,diag,p,experiment/'canon_trial/synthetic')
            shop=load_shop(experiment/'canon_trial','synthetic',profiles)
            self.assertEqual(shop.tables['stock'][0]['as_of'],date(2026,1,1))


    def test_consumed_mapping_rebuild_matches_ordinary_build(self):
        from scripts.task16c_experiment import build_from_mapped
        from canon.evidence import mapped_frames
        from tests.test_task16 import profile as runtime_profile, frame
        p=runtime_profile({'row_kinds':{'sale':[dict(kind='fee',patterns={'product_name':'^Delivery$'})]}})
        f=frame();f.loc[2]=['A',None,'Delivery',None,5,None,'completed']
        raw={'source':f}
        expected_profile=p.model_copy(deep=True)
        expected,expected_diag=build(expected_profile,raw)
        mapped,metadata=mapped_frames(p,raw,metadata=True)
        actual,actual_diag=build_from_mapped(p,mapped,metadata,'')
        self.assertEqual(set(actual),set(expected))
        for role in actual:pd.testing.assert_frame_equal(actual[role],expected[role])
        self.assertEqual(actual_diag,expected_diag)
        self.assertEqual(p.extra_columns,expected_profile.extra_columns)
        self.assertEqual(mapped,{})


    def test_data_gate_rejects_alias_reference_lost_in_mapping_repair(self):
        entry=dict(table='sales',alias_column='x_tasks',canonical_column='product_name',target_table='sales',join_column='product_name',category_column=None)
        del self.frame['x_tasks']
        with self.assertRaisesRegex(ValueError,'unavailable after deterministic mapping repair'):
            data_reason('alias_tables','sales',None,entry,self.frames,self.p)


    def test_identifiers_and_text_cannot_be_revenue_measures(self):
        entry=dict(grain='order',key=['order_id'],revenue=True)
        with self.assertRaisesRegex(ValueError,'identifier'):
            data_reason('grain','sales','order_id',entry,self.frames,self.p)
        with self.assertRaisesRegex(ValueError,'not numeric'):
            data_reason('grain','sales','product_name',entry,self.frames,self.p)

    def test_empty_string_typed_ids_validate_without_int_empty_string(self):
        tables={'orders':pd.DataFrame({'order_id':pd.Series([],dtype='str')}),
                'lines':pd.DataFrame({'order_id':pd.Series([],dtype='str')})}
        diag=dict(parse=[],duplicate_lines_removed=0,order_conflicts=0)
        report=validate(self.p,tables,diag)
        self.assertFalse(report['passed'])
        self.assertEqual(next(c for c in report['checks'] if c['name']=='order_id_present')['matched'],0)

if __name__=='__main__':unittest.main()
