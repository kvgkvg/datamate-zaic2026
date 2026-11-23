"""Synthetic rulebook regressions independent of train answers."""
import unittest
from datetime import date as D
from unittest.mock import patch
from engine import Shop, execute, Result, Abstain, Unanswerable
from engine.period import resolve, previous
from nlu.integration import parse_question_sample
from pipeline.calibrate import fit, threshold_key
from test_engine_measures import fixture


class Task13Tests(unittest.TestCase):
    def setUp(self): self.shop = Shop(fixture(), as_of='2024-03-10')

    def run_plan(self, **kw):
        plan = dict(measure='revenue', period={'kind':'this_month'})
        plan.update(kw)
        return execute(self.shop, plan)

    def test_relative_baseline_and_full_month(self):
        result = self.run_plan(period={'kind':'month','month':3,'year':2024},
                               compare_period={'kind':'last_month'}, compare_op='pct_change', output={'type':'percent'})
        self.assertEqual(result.value, 511.11)
        result = self.run_plan(compare_period={'kind':'last_month'}, compare_op='diff')
        self.assertEqual(result.value, 550)  # Feb 28 lies outside Feb 1..10
        self.assertEqual(result.evidence['compare_period']['end'], '2024-02-10')
        p = resolve({'kind':'this_month'}, D(2024,3,31))
        self.assertEqual(previous(p).end, D(2024,2,29))
        self.assertEqual(previous(resolve({'kind':'this_week'}, D(2024,3,6))).end,D(2024,2,28))
        self.assertEqual(previous(resolve({'kind':'ytd'}, D(2024,3,6))).end,D(2023,3,6))

    def test_price_event_windows_and_first_increase(self):
        result = self.run_plan(measure='qty_sold_base', period={'kind':'all_data'},
            filters=[{'dim':'product','value':'A'}], compare_to={'kind':'price_increase','n':2,'new_price':5},
            compare_op='pct_change', output={'type':'percent'})
        self.assertIsInstance(result, Result, str(result))
        self.assertEqual(result.value, 0)
        self.assertEqual(result.evidence['period'], {'start':'2024-03-02','end':'2024-03-03'})
        self.assertEqual(result.evidence['compare_period'], {'start':'2024-02-29','end':'2024-03-01'})
        # Mar 3 contains both returned and cancelled orders: neither counts.
        self.assertIsInstance(self.run_plan(compare_to={'kind':'price_increase','n':2},compare_op='diff'), Abstain)

    def test_shifts_year_and_tet(self):
        result = self.run_plan(period={'kind':'shift','shift':'afternoon','within':{'kind':'this_month'}},
                               compare_to={'kind':'morning'},compare_op='diff')
        self.assertEqual(result.value,170)
        with patch('engine.period.tet_window',return_value=(D(2024,3,1),D(2024,3,3))):
            result = self.run_plan(period={'kind':'tet','year':2024}, compare_to={'kind':'before_tet'},compare_op='diff')
        self.assertEqual(result.evidence['compare_period'],{'start':'2024-02-27','end':'2024-02-29'})
        result = self.run_plan(compare_to={'kind':'same_period_last_year'},compare_op='diff')
        self.assertIsInstance(result,Unanswerable)

    def test_ordered_outputs_and_series(self):
        def list_plan(**kw):
            return self.run_plan(**({'output':{'type':'list'}} | kw))
        result = list_plan(outputs=[{'measure':'revenue','filters':[{'dim':'payment_method','value':'cod'}]},
                                       {'measure':'revenue','filters':[{'dim':'payment_method','value':'cash'}]}])
        self.assertEqual(result.to_dict(), {'type':'list','answer':[90,180]})
        result = list_plan(series={'measure':'revenue','unit':'month','count':2,'end':'2024-03-31'})
        self.assertEqual(result.value,[90,550])
        result = list_plan(series={'measure':'revenue','unit':'month','count':2,'end':'2024-03-31','order':'desc'})
        self.assertEqual(result.value,[550,90])
        result = list_plan(measure='stock_in_big_units',filters=[{'dim':'product','value':'A'}], output={'type':'list'})
        self.assertEqual(result.value,[1,23])
        self.assertEqual(list_plan(outputs=[{'measure':'revenue'}],series={'measure':'revenue','unit':'day','count':1,'end':'2024-03-01'}).value, [100])

    def test_expiry_dedup_before_k_and_ties(self):
        result = self.run_plan(measure='expiring_lots',params={'n':20},rank={'k':2},output={'type':'list'})
        self.assertEqual(result.value,['Thuốc (M)'])
        tables=fixture()
        for row in tables['lines']: row['line_amount']=1
        shop=Shop(tables,as_of='2024-03-10')
        result=execute(shop,dict(measure='revenue',period={'kind':'day','date':'2024-03-02'},group_by=['product'],output={'type':'list'}))
        self.assertEqual(result.value,['Thuốc (M)','B (l)']) # equal values, A precedes B

    def test_new_construct_replay_and_quantity_ranking(self):
        self.assertIsInstance(self.run_plan(compare_to={'kind':'previous'}),Abstain)
        spec, _, _ = parse_question_sample({'spec':dict(measure='revenue',period={'kind':'this_month'},
            compare_to={'kind':'previous'},compare_op='pct_change',output={'type':'percent'})},
            dict(question='Doanh thu tháng này so với tháng trước tăng bao nhiêu %?',as_of_date='2024-03-10'))
        self.assertIsNone(spec.compare_period)
        tables=fixture()
        tables['lines'][0]['qty_base']=1000
        shop=Shop(tables,as_of='2024-03-10')
        result=execute(shop,dict(measure='most_popular_item',period={'kind':'all_data'},output={'type':'list'},rank={'k':2}))
        self.assertEqual(result.value,['B (l)','Thuốc (M)'])
        result=execute(shop,dict(measure='revenue',period={'kind':'this_month'},group_by=['product'],rank={'by':'code'},output={'type':'list'}))
        self.assertEqual(result.value,['Thuốc (M)','B (l)'])

    def test_temporal_prefix_and_stored_event_range(self):
        spec, _, _ = parse_question_sample({'spec':dict(measure='revenue',
            period={'kind':'month','month':3,'year':2026},compare_period={'kind':'month','month':2,'year':2026},
            compare_op='pct_change',output={'type':'percent'})},
            dict(question='So với tháng liền trước, doanh thu tháng 3 năm 2026 thay đổi bao nhiêu %?',as_of_date='2026-03-21'))
        self.assertEqual(spec.period.month,3)
        self.assertEqual(spec.compare_period.start,D(2026,2,1))
        self.assertEqual(spec.compare_period.end,D(2026,2,28))
        spec, _, _ = parse_question_sample({'spec':dict(measure='qty_sold_base',
            period={'kind':'date_range','start':'2025-05-07','end':'2025-05-20'},
            compare_period={'kind':'date_range','start':'2025-04-23','end':'2025-05-06'},
            compare_op='pct_change',output={'type':'percent'})},
            dict(question='Ngày 07/05/2025 hàng tăng giá; 14 ngày kể từ ngày đó so với 14 ngày trước tăng bao nhiêu %?',as_of_date='2025-05-30'))
        self.assertEqual(spec.period.kind,'date_range')
        self.assertEqual(spec.period.end,D(2025,5,20))

    def test_fit_features_and_unseen_stratum(self):
        rows=[dict(id='a', candidate={'type':'number','answer':1},features={'tied':False,'vote_share':1,'derived_dependency':True,'entity_confidence':.9})]
        key=threshold_key(rows[0],'type_provenance_entity')
        self.assertEqual(key,'number|derived=True|entity=fuzzy')
        cal=fit(rows,{'a':{}},lambda p,a:-1,'type_provenance_entity')
        self.assertEqual(cal['thresholds'][key],1.01)
        self.assertEqual(cal['default_threshold'],1.01)


class CalibrationIsolationTests(unittest.TestCase):
    def test_held_out_labels_do_not_fit_own_thresholds(self):
        import json
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from contextlib import redirect_stdout
        from io import StringIO
        from pipeline.calibrate import calibrate
        from pipeline.common import write
        questions = {'a':{'business_id':'shop_a'},'b':{'business_id':'shop_b'}}
        answers = {'a':{'answer':1},'b':{'answer':1}}
        def score(pred, gold):
            return 0 if pred['type']=='abstain' else 1 if pred['answer']==gold['answer'] else -1
        rows = [dict(id=key,candidate={'type':'number','answer':1},features={'tied':False,'vote_share':1,
                'entity_confidence':1,'derived_dependency':False}) for key in questions]
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            (folder/'run.json').write_text(json.dumps({'split':'train'}))
            write(folder/'pred.jsonl',rows)
            with patch('pipeline.calibrate.train_data',return_value=(questions,answers)), \
                 patch('pipeline.calibrate.evaluator',return_value=SimpleNamespace(score_single_prediction=score)), \
                 redirect_stdout(StringIO()):
                before=calibrate(folder)
                answers['a']['answer']=999
                after=calibrate(folder)
        self.assertEqual(before['model'],'type')
        self.assertEqual(after['model'],'type')
        self.assertEqual(before['folds']['shop_a'],after['folds']['shop_a'])
        self.assertNotEqual(before['folds']['shop_b'],after['folds']['shop_b'])
