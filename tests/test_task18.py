"""Synthetic proofs for explicit reductions and value-preserving output adaptation."""
import copy
import unittest
from unittest.mock import patch
from pydantic import ValidationError
from engine import Shop, QuerySpec, execute, Result, Abstain, Unanswerable
from engine.query import table_to_list, Filter
from engine.repair import parse_sample
from pipeline.prompt import request_schema, summarize, build_messages
from nlu.integration import parse_question_sample
from test_engine_measures import fixture


class Task18Tests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop(fixture(), as_of='2024-03-10')

    def plan(self, **kw):
        return dict(measure='revenue', period={'kind':'this_month'}, **kw)

    def answer(self, expected, **kw):
        result = execute(self.shop, self.plan(**kw))
        self.assertIsInstance(result, Result, str(result))
        self.assertEqual(result.value, expected)
        return result

    def test_group_count_any_and_percentage(self):
        # Three orders for one customer, two for the other; anonymous sales
        # and cancelled/returned orders cannot enter the denominator.
        common = dict(measure='order_count', group_by=['customer'],
                      threshold={'comparator':'ge','value':3})
        plan = self.plan(output={'type':'number'}, reduction={'op':'count'})
        plan.update(common)
        self.assertEqual(execute(self.shop, plan).value, 1)
        plan.update(output={'type':'percent'}, reduction={'op':'percent'})
        self.assertEqual(execute(self.shop, plan).value, 50)
        plan.update(output={'type':'boolean'}, reduction={'op':'any'})
        self.assertTrue(execute(self.shop, plan).value)
        plan['threshold']['value'] = 100
        self.assertFalse(execute(self.shop, plan).value)
        plan.update(output={'type':'number'}, reduction={'op':'count'})
        self.assertEqual(execute(self.shop, plan).value, 0)
        plan.update(output={'type':'percent'}, reduction={'op':'percent'},
                    filters=[{'dim':'channel','value':'absent'}])
        self.assertIsInstance(execute(self.shop, plan), Unanswerable)

    def test_day_count_and_distinct_order_count_per_product(self):
        self.answer(2, group_by=['day'], threshold={'comparator':'ge','value':180},
                    reduction={'op':'count'})
        plan = self.plan(group_by=['product'], threshold={'comparator':'ge','value':2},
                         reduction={'op':'count'})
        plan['measure'] = 'order_count'
        # Duplicate lines must not inflate distinct orders.
        tables = fixture(); tables['lines'].append(dict(tables['lines'][1]))
        self.assertEqual(execute(Shop(tables, as_of='2024-03-10'), plan).value, 1)

    def test_collection_count_distinct_exists_and_no_implicit_reduction(self):
        plan = self.plan(reduction={'op':'count'})
        plan['measure'] = 'unsold_items'
        empty = execute(self.shop, plan)
        self.assertEqual(empty.value, 0)
        self.assertIs(type(empty.value), int)
        plan['measure'] = 'expiring_lots'; plan['params'] = {'n':10}
        self.assertEqual(execute(self.shop, plan).value, 2)
        plan['reduction']['distinct_by'] = 'product'
        self.assertEqual(execute(self.shop, plan).value, 1)
        plan.update(output={'type':'boolean'}, reduction={'op':'any'})
        self.assertTrue(execute(self.shop, plan).value)
        plan.update(output={'type':'number'}, reduction=None)
        self.assertIsInstance(execute(self.shop, plan), Abstain)
        plan['reduction'] = {'op':'count', 'distinct_by':'absent'}
        self.assertIsInstance(execute(self.shop, plan), Abstain)

    def test_monotonicity_uses_all_pairs_and_strict_inequality(self):
        outputs = [dict(measure='revenue',period={'kind':'day','date':d})
                   for d in ('2024-03-01','2024-03-02','2024-03-03')]
        plan = self.plan(outputs=outputs, output={'type':'boolean'}, reduction={'op':'increasing'})
        self.assertFalse(execute(self.shop, plan).value)  # final pair falls
        plan['outputs'] = outputs[:2]
        self.assertTrue(execute(self.shop, plan).value)
        plan['outputs'] = [outputs[0], outputs[0]]
        self.assertFalse(execute(self.shop, plan).value)
        plan['outputs'] = outputs[1:]
        plan['reduction']['op'] = 'decreasing'
        self.assertTrue(execute(self.shop, plan).value)
        plan['outputs'] = outputs[:1]
        self.assertIsInstance(execute(self.shop, plan), Abstain)
        plan['outputs'] = [dict(measure='revenue',period={'kind':'day','date':'2020-01-01'}), outputs[0]]
        self.assertIsInstance(execute(self.shop, plan), Unanswerable)

    def test_series_and_nlu_preserve_explicit_boolean_sequence(self):
        plan = self.plan(series=dict(measure='revenue',unit='day',count=2,end='2024-03-02'),
                         output={'type':'boolean'},reduction={'op':'increasing'})
        spec, _, _ = parse_question_sample({'spec':plan},
            {'question':'Xu hướng?', 'as_of_date':'2024-03-10'})
        self.assertIsNotNone(spec.series)
        self.assertTrue(execute(self.shop, spec).value)
        for conflict in ({'group_by':['day']}, {'rank':{'k':1}}):
            with self.subTest(conflict=conflict), self.assertRaises(ValueError):
                parse_question_sample({'spec':dict(plan,**conflict)},
                    {'question':'Xu hướng?', 'as_of_date':'2024-03-10'})

    def test_strict_reduction_validation_and_schema(self):
        plans = [self.plan(reduction={'op':'count'}),
                 self.plan(group_by=['customer'], reduction={'op':'percent'}, output={'type':'percent'}),
                 self.plan(group_by=['day'], reduction={'op':'count'},rank={'k':1}),
                 self.plan(group_by=['day'], reduction={'op':'count'},compare_op='diff'),
                 self.plan(group_by=['day'], reduction={'op':'count','distinct_by':'day'}),
                 self.plan(group_by=['day'], reduction={'op':'any'}),
                 self.plan(reduction={'op':'sum'}),
                 self.plan(reduction={'op':'increasing'}, output={'type':'boolean'})]
        for plan in plans:
            with self.subTest(plan=plan), self.assertRaises(ValidationError):
                QuerySpec.model_validate(plan)
        with self.assertRaises(ValueError):
            parse_sample({'spec':self.plan(group_by=['day'],reduction={'op':'count','typo':1})})
        for plan in (
            self.plan(group_by=['day'], reduction={'op':'count'},
                      outputs=[{'measure':'revenue'}]),
            self.plan(output={'type':'boolean'}, reduction={'op':'increasing'},
                      outputs=[{'measure':'revenue'}],
                      series=dict(measure='revenue',unit='day',count=2,end='2024-03-02'))):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                parse_sample({'spec':plan})
        schema = request_schema(summarize(self.shop))
        self.assertIn('reduction',schema['properties'])
        self.assertIn('percent',schema['$defs']['Reduction']['properties']['op']['enum'])
        messages = build_messages({'id':'synthetic','business_id':'synthetic','question':'Xu hướng?',
                                   'as_of_date':'2024-03-10'}, self.shop, '')
        self.assertIn('reduction={op:count}', messages[0]['content'])

    def test_table_projection_preserves_order_values_and_empty(self):
        table = {'columns':['name','revenue'], 'rows':[['B',3],['A',8],['B',3]]}
        original = copy.deepcopy(table)
        self.assertEqual(table_to_list(table), ['B','A','B'])
        self.assertEqual(table_to_list(table,['revenue']), [3,8,3])
        self.assertEqual(table, original)
        self.assertEqual(table_to_list({'columns':['name'],'rows':[]}), [])
        for cols in (['missing'], ['name','revenue']):
            with self.assertRaises(Abstain): table_to_list(table,cols)
        with self.assertRaises(Abstain): table_to_list({'columns':['name'],'rows':[[]]})
        with patch('engine.query.evaluate', return_value=table):
            self.answer(['B','A','B'],output={'type':'list'})
            self.answer(table,output={'type':'table'})
            self.assertIsInstance(execute(self.shop,self.plan()),Abstain)

    def test_replay_compares_pipeline_serialized_dates(self):
        from datetime import date
        from scripts.task18_replay import serialized_result
        result = Result({'columns':['day','value'],'rows':[[date(2024,3,1),5]]}, 'table')
        self.assertEqual(serialized_result(result), {'type':'table','answer':{
            'columns':['day','value'],'rows':[['2024-03-01',5]]}})

    def test_replay_preserves_only_an_identical_archived_engine_exception(self):
        from scripts.task18_replay import execute_cached
        spec = QuerySpec.model_validate(dict(self.plan(),measure='other_tables',group_by=['day']))
        sample = dict(result={'type':'abstain','reason_code':'engine_exception'},error="KeyError: 'table'")
        answer, result = execute_cached(self.shop,spec,sample)
        self.assertIsNone(answer)
        self.assertEqual(result,sample['result'])
        sample['error'] = 'KeyError: another error'
        with self.assertRaises(KeyError): execute_cached(self.shop,spec,sample)

    def test_replay_lock_rejects_overlap_and_releases_after_failure(self):
        import tempfile
        from pathlib import Path
        from scripts import task18_replay as module
        with tempfile.TemporaryDirectory() as directory, patch.object(module,'ROOT',Path(directory)):
            def overlap(*args):
                with self.assertRaisesRegex(RuntimeError,'Another Task 18 replay'):
                    module.replay(None,None)
                raise ValueError('synthetic failure')
            with patch.object(module,'_replay',side_effect=overlap), self.assertRaises(ValueError):
                module.replay(None,None)
            with patch.object(module,'_replay',return_value='released'):
                self.assertEqual(module.replay(None,None),'released')

    def test_replay_checks_every_sample_but_shares_identical_plans(self):
        from scripts import task18_replay as module
        plan = QuerySpec.model_validate(self.plan())
        memo = {}; sample = dict(result={'type':'number','answer':550})
        with patch.object(module,'execute',wraps=execute) as call:
            first = module.replay_sample(self.shop,plan,sample,None,memo)
            second = module.replay_sample(self.shop,plan,sample,None,memo)
            self.assertEqual(call.call_count,1)
            self.assertEqual(first[1],sample['result'])
            self.assertEqual(second[1],sample['result'])
            self.assertTrue(first[2]); self.assertFalse(second[2])
            changed = plan.model_copy(update={'filters':[Filter(dim='channel',value='absent')]})
            self.assertEqual(module.replay_sample(self.shop,changed,sample,None,memo)[1]['answer'],0)
            self.assertEqual(call.call_count,2)
