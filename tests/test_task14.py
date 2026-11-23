"""Generic answer-format canonicalization and next-generation request regressions."""
import json
import unittest
from engine import Shop, QuerySpec, execute
from engine.repair import repair_spec
from nlu.integration import parse_question_sample
from pipeline.prompt import request_schema, summarize, build_messages
from test_engine_measures import fixture


class Task14Tests(unittest.TestCase):
    def setUp(self):
        self.shop = Shop(fixture(), as_of='2024-03-10')
        self.plan = dict(measure='revenue', period={'kind':'this_month'}, output={'type':'number'})

    def test_scalar_contract_and_merge_precedence(self):
        raw = dict(self.plan, measure=None, filters=[], outputs=[dict(measure='order_count',
                   period={'kind':'all_data'}, filters=[{'dim':'status','value':'completed'}])])
        spec, repairs = repair_spec(raw)
        self.assertEqual(spec['measure'], 'order_count')
        self.assertEqual(spec['period'], self.plan['period'])
        self.assertEqual(len(spec['filters']), 1)
        self.assertIsNone(spec['outputs'])
        self.assertIn('spec.measure:from_single_output', repairs)
        for type_ in ('number','percent','table','string','date','boolean'):
            spec, repairs = repair_spec(dict(self.plan, output={'type':type_},
                outputs=[{'measure':'revenue'},{'measure':'order_count'}],
                series={'measure':'revenue','unit':'day','count':1,'end':'2024-03-01'}))
            self.assertIsNone(spec['outputs'])
            self.assertIsNone(spec['series'])
            self.assertTrue(repairs)
        result = execute(self.shop, QuerySpec(**dict(self.plan, outputs=[{'measure':'order_count'}])))
        self.assertEqual(result.type, 'number')
        self.assertTrue(result.evidence['repairs'])

    def test_single_list_and_conflict_preference(self):
        plan = dict(self.plan, output={'type':'list'}, outputs=[{'measure':'revenue'}])
        self.assertEqual(execute(self.shop, plan).value, [550])
        series = dict(measure='order_count',unit='day',count=1,end='2024-03-01')
        spec, repairs = repair_spec(dict(plan, series=series))
        self.assertIsNone(spec['outputs'])
        self.assertEqual(spec['series'], series)
        self.assertIn('spec.outputs:prefer_series', repairs)
        spec, repairs = repair_spec(dict(plan, series={'measure':'revenue','unit':None,'count':None}))
        self.assertIsNone(spec['series'])
        self.assertEqual(len(spec['outputs']), 1)

    def test_recursive_redundant_children(self):
        raw = dict(self.plan, output={'type':'list'}, outputs=[dict(measure=None,
              outputs=[dict(measure=None, outputs=[{'measure':'revenue'}])])])
        spec, repairs = repair_spec(raw)
        self.assertEqual(spec['outputs'], [{'measure':'revenue'}])
        self.assertTrue(any('outputs[0].outputs[0].measure' in r for r in repairs))
        self.assertEqual(execute(self.shop, spec).value, [550])
        raw['outputs'] = [dict(measure='revenue', output={'type':'list'}, outputs=[{'measure':'revenue'}])]
        with self.assertRaisesRegex(ValueError, 'scalar children'):
            repair_spec(raw)

    def test_comparison_needs_question_family(self):
        for type_, op in [('percent','pct_change'), ('number','diff')]:
            spec, repairs, _ = parse_question_sample({'spec':dict(self.plan, output={'type':type_},
                compare_to={'kind':'previous'})}, dict(question='Doanh thu tháng này so với tháng trước?',as_of_date='2024-03-10'))
            self.assertEqual(spec.compare_op, op)
            self.assertTrue(any('comparison_family' in r for r in repairs))
        spec, repairs, _ = parse_question_sample({'spec':dict(self.plan, compare_to={'kind':'previous'})},
            dict(question='Doanh thu tháng này?',as_of_date='2024-03-10'))
        self.assertIsNone(spec.compare_op)
        self.assertEqual(execute(self.shop, spec).type, 'abstain')

    def test_rendered_schema_order_and_prompt(self):
        schema = json.loads(json.dumps(request_schema(summarize(self.shop))))
        keys = list(schema['properties'])
        self.assertLess(keys.index('output'), keys.index('outputs'))
        self.assertLess(keys.index('output'), keys.index('series'))
        self.assertEqual(schema['required'], keys)
        messages = build_messages(dict(id='q',question='Doanh thu?',as_of_date='2024-03-10'),self.shop,'')
        self.assertIn('outputs=null, series=null', messages[0]['content'])
        self.assertIn('JSON compact', messages[0]['content'])


class BankTests(unittest.TestCase):
    def test_prefers_correct_constructs_and_earlier_fallbacks(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        from contextlib import redirect_stdout
        from io import StringIO
        from pipeline.common import write, read
        from scripts.build_bank import build
        questions = {key:dict(id=key,business_id='shop',question='Q',as_of_date='2024-03-10') for key in ('a','b','c')}
        answers = {key:dict(answer=1) for key in questions}
        scalar = QuerySpec(measure='revenue',period={'kind':'all_data'}).model_dump(mode='json')
        multi = dict(scalar,output={'type':'list','columns':[]},outputs=[dict(measure='revenue',period=None,filters=[])])
        def row(qid, spec, answer=1):
            return dict(id=qid,question_id=qid,spec=spec,result=dict(type=spec['output']['type'],answer=answer))
        with tempfile.TemporaryDirectory() as temp:
            new, old = Path(temp)/'new', Path(temp)/'old'
            new.mkdir(); old.mkdir()
            write(new/'exec.jsonl',[row('a',multi),row('b',scalar),row('c',multi,2)])
            write(old/'exec.jsonl',[row('a',scalar),row('b',scalar)])
            with patch('scripts.build_bank.train_data',return_value=(questions,answers)), \
                 patch('scripts.build_bank.evaluator',return_value=SimpleNamespace(score_single_prediction=lambda p,a:1 if p['answer']==a['answer'] else -1)), \
                 redirect_stdout(StringIO()):
                rows = build([new,old],Path(temp)/'bank.jsonl')
            self.assertEqual([r['id'] for r in rows], ['a','b'])
            self.assertEqual(rows[0]['constructs'], ['outputs'])
            self.assertEqual(rows[1]['provenance'], str(old.resolve()))
            self.assertTrue(all(r['business_id']=='shop' for r in rows))

    def test_rejects_public_and_changed_semantics(self):
        import tempfile
        from pathlib import Path
        from pipeline.common import write
        from scripts.build_bank import build
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            (folder/'run.json').write_text('{"split":"public"}')
            with self.assertRaisesRegex(ValueError,'train run'):
                build([folder],folder/'bank.jsonl')
