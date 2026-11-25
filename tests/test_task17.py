"""Synthetic regressions for explicit comparator families and audit witnesses."""
import unittest

from engine import Shop, execute, Result, Unanswerable
from nlu.integration import parse_question_sample
from pipeline.common import evaluator
from scripts.task17_audit import classify, shape_witness
from scripts.task17_replay import corrected_spec
from test_engine_measures import fixture


class Task17Tests(unittest.TestCase):
    def parse(self, text, kind='same_period_last_year', op='pct_change'):
        plan = dict(measure='revenue', period={'kind':'this_month'},
                    compare_to={'kind':kind}, compare_op=op, output={'type':'percent'})
        return parse_question_sample({'spec':plan}, dict(question=text, as_of_date='2024-03-10'))

    def test_explicit_month_replaces_year_and_executes_partial_month(self):
        spec, _, changes = self.parse('Doanh thu tháng này so với cùng kỳ tháng trước tăng bao nhiêu %?')
        self.assertEqual(spec.compare_to.kind, 'previous')
        self.assertIsNone(spec.compare_period)
        self.assertIn('compare_to:explicit_previous', changes)
        shop = Shop(fixture(), as_of='2024-03-10')
        result = execute(shop, spec)
        # The February fixture sale is on the 28th, outside the comparable
        # month-to-date window. Crucially, the year-ago window is not selected.
        self.assertIsInstance(result, Unanswerable)
        # Add a sale in the comparable window to verify actual arithmetic.
        tables = fixture()
        order = dict(tables['orders'][0], order_id='prior', order_date='2024-02-05', order_ts=None)
        tables['orders'].append(order)
        tables['lines'].append(dict(tables['lines'][0], order_id='prior', line_amount=100))
        result = execute(Shop(tables, as_of='2024-03-10'), spec)
        self.assertIsInstance(result, Result, str(result))
        self.assertEqual(result.value, 450)
        self.assertEqual(result.evidence['compare_period'], {'start':'2024-02-01','end':'2024-02-10'})

    def test_explicit_year_and_shorthand(self):
        spec, _, _ = self.parse('Doanh thu tháng này so với cùng kỳ năm trước tăng bao nhiêu %?', kind='previous')
        self.assertEqual(spec.compare_to.kind, 'same_period_last_year')
        spec, _, _ = self.parse('Doanh thu tháng này so với cùng kỳ th trước tăng bao nhiêu %?')
        self.assertEqual(spec.compare_to.kind, 'previous')

    def test_other_families_and_ambiguous_wording_preserved(self):
        for text in ('So với năm ngoái, doanh thu tăng bao nhiêu %?',
                     'So với cùng kỳ tháng trước và cùng kỳ năm trước, doanh thu thế nào?'):
            spec, _, changes = self.parse(text)
            self.assertEqual(spec.compare_to.kind, 'same_period_last_year')
            self.assertFalse(any(c.startswith('compare_to:explicit_') for c in changes))
        spec, _, _ = self.parse('Sau lần tăng giá, bán nhiều hơn bao nhiêu %?', kind='previous')
        self.assertEqual(spec.compare_to.kind, 'previous')

    def test_noncomparison_does_not_invent_operation(self):
        spec, _, _ = self.parse('Cùng kỳ tháng trước bán được bao nhiêu tiền?', op=None)
        self.assertEqual(spec.compare_to.kind, 'same_period_last_year')

    def test_replay_changes_only_comparator_and_conflicting_baseline(self):
        from copy import deepcopy
        original = dict(measure='revenue',period={'kind':'this_month'},
                        filters=[dict(dim='payment_method',value='cash')],
                        compare_op='pct_change',compare_to={'kind':'same_period_last_year'},
                        compare_period={'kind':'last_month'},output={'type':'percent'})
        saved = deepcopy(original)
        question = dict(question='So với cùng kỳ tháng trước tăng bao nhiêu %?')
        new = corrected_spec(dict(spec=original),question)
        self.assertEqual(original,saved)
        old = __import__('engine').QuerySpec.model_validate(original).model_dump(mode='json')
        updated = new.model_dump(mode='json')
        self.assertEqual({k:v for k,v in old.items() if k not in ('compare_to','compare_period')},
                         {k:v for k,v in updated.items() if k not in ('compare_to','compare_period')})
        self.assertIsNone(corrected_spec(dict(spec=new.model_dump()),question))

    def test_taxonomy_checks_period_before_canonical_hypothesis(self):
        score=evaluator().score_single_prediction
        question=dict(question='Doanh thu tháng 3/2024 là bao nhiêu?',as_of_date='2024-03-31')
        ref=dict(type='number',answer=100)
        candidate=dict(type='number',answer=200)
        record=dict(candidate=candidate,features={'vote_share':1})
        sample=dict(spec=dict(measure='revenue',period=dict(kind='month',month=3,year=2024)),
                    result=candidate,data_range=dict(start='2024-01-01',end='2024-03-31'))
        self.assertEqual(classify(question,ref,candidate,record,[sample],score)[0],'canon_data')
        sample['spec']['period']['month']=2
        self.assertEqual(classify(question,ref,candidate,record,[sample],score)[:2],('spec_wrong','mechanical'))

    def test_format_witness_requires_value_equivalence(self):
        score = evaluator().score_single_prediction
        table = dict(type='table', answer={'columns':['name','value'], 'rows':[['A',12],['B',8]]})
        self.assertEqual(shape_witness(table, dict(type='list', answer=['A','B']), score), 'table_column_to_list')
        self.assertIsNone(shape_witness(table, dict(type='list', answer=['B','A']), score))

    def test_taxonomy_precedence(self):
        score = evaluator().score_single_prediction
        ref = dict(type='number', answer=12)
        abstain = dict(type='abstain')
        record = dict(candidate=ref, features={'vote_share':.5})
        question = dict(question='Một số?', as_of_date='2024-03-10')
        self.assertEqual(classify(question,ref,abstain,record,[],score)[0], 'calibration_abstain')
        record['candidate'] = dict(type='number', answer=9)
        self.assertEqual(classify(question,ref,abstain,record,[{'result':ref}],score)[0], 'vote_split')


if __name__ == '__main__': unittest.main()
