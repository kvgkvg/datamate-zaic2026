"""Cloud build regressions, using synthetic inputs only."""
import unittest

import pandas as pd

from canon.builder import build
from canon.profile import Profile
from canon.validate import validate


def profile(fields, role='sales', rules=None, units=None):
    return Profile.model_validate(dict(shop='synthetic',
        tables=[dict(name='book', role=role, sources=[dict(name='source')])],
        mappings={'book': dict(columns={'source': {c: dict(field=f, description=c) for c, f in fields.items()}})},
        rules={'book': rules or {}}, units=units or {}))


class BuildBlockersTests(unittest.TestCase):
    def test_literal_vietnamese_date_format_is_applied_before_normalizing(self):
        p = profile({'Date': 'order_date'})
        p.mappings['book'].columns['source']['Date'].date_format = '%d thg %m %Y'
        tables, d = build(p, {'source': pd.DataFrame({'Date': ['1 thg 6 2025']})})
        self.assertEqual(tables['orders']['order_date'].iloc[0], pd.Timestamp('2025-06-01'))
        self.assertTrue(validate(p, tables, d)['passed'])

    def test_readme_conversions_are_preserved_in_canonical_output(self):
        p = profile({'Qty': 'qty'}, units=dict(conversions=[dict(product='p', unit='box', factor_to_base=6)]))
        tables, _ = build(p, {'source': pd.DataFrame({'Qty': [1]})})
        self.assertEqual(tables['unit_conversions']['factor_to_base'].tolist(), [6])

    def test_failed_line_source_is_a_real_blocker(self):
        p = profile({'ID': 'order_id'}, role='orders')
        p.tables.append(p.tables[0].model_copy(update={'name': 'missing_lines', 'role': 'lines'}))
        tables, d = build(p, {'source': pd.DataFrame({'ID': ['A']})})
        self.assertFalse(validate(p, tables, d)['passed'])

    def test_stale_maps_follow_source_column_and_extra_parse_is_omitted(self):
        p = profile({'ID': 'order_id', 'Outcome': 'status', 'Unused': 'extra'},
                    rules=dict(value_maps={'x_outcome': {'done': 'completed'}}))
        p.mappings['book'].columns['source']['Unused'].kind = 'number'
        tables, d = build(p, {'source': pd.DataFrame([['A', 'done', 'bad']], columns=['ID', 'Outcome', 'Unused'])})
        self.assertEqual(tables['orders']['status'].tolist(), ['completed'])
        self.assertFalse(any(m.get('column') == 'Unused' for m in d['parse']))
        self.assertTrue(validate(p, tables, d)['passed'])

    def test_semantic_extra_status_is_used(self):
        p = profile({'State': 'extra'}, rules=dict(value_maps={'x_state': {'sent': 'delivering'}}))
        p.mappings['book'].columns['source']['State'].semantic = 'status'
        tables, _ = build(p, {'source': pd.DataFrame({'State': ['sent']})})
        self.assertEqual(tables['orders']['status'].tolist(), ['delivering'])

    def test_row_ids_keep_identical_recordings_and_are_stable(self):
        p = profile({'Qty': 'qty'})
        frame = pd.DataFrame({'Qty': [1, 1, 2]}, index=[9, 9, 9])
        a, _ = build(p, {'source': frame})
        b, _ = build(p, {'source': frame})
        self.assertEqual(len(a['orders']), 3)
        self.assertEqual(len(a['lines']), 3)
        self.assertEqual(a['orders']['order_id'].tolist(), b['orders']['order_id'].tolist())

    def test_ticket_groups_and_sources_are_distinct(self):
        p = profile({'Ticket': 'line_no', 'Qty': 'qty'})
        tables, _ = build(p, {'source': pd.DataFrame({'Ticket': [1, 1, 2, None], 'Qty': [1, 2, 1, 1]})})
        self.assertEqual(len(tables['orders']), 3)
        self.assertEqual(len(tables['lines']), 4)

    def test_order_only_ticket_group_survives_line_no_demotion(self):
        p = profile({'Ticket': 'line_no', 'Memo': 'note'}, role='orders')
        tables, _ = build(p, {'source': pd.DataFrame({'Ticket': [1, 1, 2], 'Memo': ['a', 'b', 'c']})})
        self.assertEqual(len(tables['orders']), 2)
        self.assertEqual(len(tables['lines']), 3)

    def test_notes_and_order_only_ticket_ledger(self):
        p = profile({'Memo': 'note'}, role='orders', rules=dict(return_note_tokens=['warranty']))
        tables, d = build(p, {'source': pd.DataFrame({'Memo': ['routine', 'warranty visit', 'đang giao', 'đã hủy']})})
        self.assertEqual(tables['orders']['status'].tolist(), ['completed', 'returned', 'delivering', 'cancelled'])
        self.assertTrue(tables['lines']['is_non_goods'].all())
        self.assertTrue(validate(p, tables, d)['passed'])

    def test_default_does_not_hide_unknown_status(self):
        p = profile({'State': 'status'})
        tables, d = build(p, {'source': pd.DataFrame({'State': ['unknown']})})
        self.assertFalse(validate(p, tables, d)['passed'])

    def test_conversion_table_chains_names_base_fallback_and_source_qty_base(self):
        p = profile({'Product': 'product_name', 'Unit': 'unit', 'Qty': 'qty', 'Base': 'qty_base'},
                    units=dict(table='conversions', chained=True))
        p = Profile.model_validate(dict(p.model_dump(), tables=p.model_dump()['tables'] + [
            dict(name='conversions', role='unit_conversions', sources=[dict(name='units')])],
            mappings=dict(p.model_dump()['mappings'], conversions=dict(columns={'units': {
                f: dict(field=f, description=f) for f in ['product', 'unit', 'factor_to_base']}}))))
        tables, d = build(p, {'source': pd.DataFrame([
            [' Widget ', 'case', 2, None], ['widget', 'piece', 3, None],
            ['other', 'single', 4, None], ['widget', 'case', 2, 99]], columns=['Product', 'Unit', 'Qty', 'Base']),
            'units': pd.DataFrame([['WIDGET', 'case', 3], ['WIDGET', 'box', 4], ['WIDGET', 'piece', 1]],
                                  columns=['product', 'unit', 'factor_to_base'])})
        self.assertEqual(tables['lines']['qty_base'].tolist(), [24, 3, 4, 99])
        self.assertTrue(validate(p, tables, d)['passed'])
        p.units.table = None
        from canon.builder import _conversion_factors
        self.assertEqual(_conversion_factors(p, tables)[('widget', 'case')], 12)

    def test_only_blockers_affect_result_and_zero_total_passes(self):
        p = profile({'State': 'status'})
        orders = pd.DataFrame({'order_id': list(range(100)), 'status': ['completed'] * 95 + ['unknown'] * 5})
        lines = pd.DataFrame({'order_id': list(range(100)), 'qty': [1] * 100, 'unit_price': [1] * 100,
                              'line_amount': [1] * 90 + [0] * 10})
        # Amount tolerance is 1 dong, so create a real discrepancy.
        lines.loc[90:, 'line_amount'] = 5
        d = dict(parse=[dict(table='book', source='source', column='Date', field='order_date', parsed=95, total=100, examples=[])],
                 order_conflicts=2, duplicate_lines_removed=0)
        report = validate(p, dict(orders=orders, lines=lines), d)
        self.assertTrue(report['passed'])
        self.assertTrue(all(c['passed'] for c in report['checks'] if c['total'] == 0))
        self.assertIn('line_amount_arithmetic', {w.get('check') for w in report['warnings']})
        orders.loc[0, 'status'] = 'unknown'
        self.assertFalse(validate(p, dict(orders=orders, lines=lines), d)['passed'])
        orders.loc[0, 'status'] = 'completed'
        d['parse'][0]['parsed'] = 94
        self.assertFalse(validate(p, dict(orders=orders, lines=lines), d)['passed'])
        d['parse'][0]['parsed'] = 95
        p.units.table = 'conversions'
        lines['qty_base'] = [1] * 90 + [None] * 10
        self.assertTrue(validate(p, dict(orders=orders, lines=lines), d)['passed'])
        lines.loc[0, 'qty_base'] = None
        self.assertFalse(validate(p, dict(orders=orders, lines=lines), d)['passed'])
        self.assertFalse(validate(p, dict(orders=orders, lines=lines.iloc[:0]), d)['passed'])
