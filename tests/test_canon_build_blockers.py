"""Cloud build regressions, using synthetic inputs only."""
import unittest

import pandas as pd

from canon.builder import build
from canon.profile import Profile, Rules, Source
from canon.validate import validate


def profile(fields, role='sales', rules=None, units=None):
    return Profile.model_validate(dict(shop='synthetic',
        tables=[dict(name='book', role=role, sources=[dict(name='source')])],
        mappings={'book': dict(columns={'source': {c: dict(field=f, description=c) for c, f in fields.items()}})},
        rules={'book': rules or {}}, units=units or {}))


class BuildBlockersTests(unittest.TestCase):
    def test_order_headers_inherit_without_fill_down_rules(self):
        from canon.schema import Order
        # Exercise every header, including dates, booleans and monetary values.
        headers = {f: ('2026-01-01' if f in ('order_date', 'order_ts', 'due_date') else
                       True if f.startswith('is_') else
                       10 if f in ('goods_total', 'order_discount', 'shipping_fee', 'payable_total',
                                   'paid_at_order', 'debt_remaining_at_end') else
                       'completed' if f == 'status' else 'cash' if f == 'payment_method' else 'header')
                   for f in Order.model_fields if f != 'order_id'}
        p = profile({f: f for f in ['order_id', 'qty', *headers]})
        for role in ('sales', 'lines'):
            p.tables[0].role = role
            for with_rules in (True, False):
                p.rules = {'book': Rules()} if with_rules else {}
                p = Profile.model_validate(p.model_dump())
                rows = [dict(order_id='A', qty=1, **headers), dict(order_id='', qty=2),
                        dict(order_id='A', qty=3), dict(order_id='B', qty=4)]
                tables, _ = build(p, {'source': pd.DataFrame(rows)})
                lines = tables['lines']
                self.assertEqual(lines['order_id'].tolist(), ['A', 'A', 'A', 'B'])
                for field in headers:
                    self.assertTrue(lines.loc[:2, field].eq(lines.loc[0, field]).all(), field)
                    if field != 'status':
                        self.assertTrue(pd.isna(lines.loc[3, field]), field)
                self.assertEqual(tables['orders']['status'].tolist(), ['completed', 'completed'])

    def test_negative_quantity_marks_entire_order_returned(self):
        p = profile({'ID': 'order_id', 'Qty': 'qty', 'State': 'status'},
                    rules=dict(return_methods=['negative_qty']))
        tables, _ = build(p, {'source': pd.DataFrame({
            'ID': ['A', '', '', 'B'], 'Qty': [1, -1, 2, 1],
            'State': ['completed', None, None, 'completed']})})
        self.assertEqual(tables['orders']['status'].tolist(), ['returned', 'completed'])

    def test_generic_non_goods_require_no_catalogue_match(self):
        p = profile({f: f for f in ['order_id', 'product_name', 'line_amount', 'qty']},
                    units=dict(quantities_are_base=True))
        p.tables.append(p.tables[0].model_copy(update={'name': 'catalogue', 'role': 'products',
                                                    'sources': [Source(name='catalogue')]}))
        p = Profile.model_validate(dict(p.model_dump(), mappings=dict(p.model_dump()['mappings'],
            catalogue=dict(columns={'catalogue': {'name': dict(field='name', description='')}}))))
        names = ['Voucher', 'Dùng 25 điểm', 'Phí ship', 'Phí giao hàng', 'Phí phục vụ',
                 'Adjustment', 'Voucher product', 'Ordinary missing qty']
        data = pd.DataFrame(dict(order_id=[str(i) for i in range(8)], product_name=names,
                                 line_amount=[10, 10, 10, 10, 10, -10, -10, 10],
                                 qty=[None] * 6 + [1, None]))
        tables, d = build(p, {'source': data, 'catalogue': pd.DataFrame({'name': ['Voucher product']})})
        self.assertEqual(tables['lines']['is_non_goods'].tolist(), [True] * 6 + [False, False])
        check = next(c for c in validate(p, tables, d)['checks'] if c['name'] == 'qty_base_availability')
        self.assertEqual((check['matched'], check['total']), (1, 2))
        # The same tokens work without an available catalogue.
        p.tables = p.tables[:1]
        tables, _ = build(p, {'source': data})
        self.assertTrue(tables['lines']['is_non_goods'].iloc[:7].all())

    def test_semantic_extra_status_uses_canonical_value_map(self):
        p = profile({'ID': 'order_id', 'Outcome': 'extra', 'Qty': 'qty'},
                    rules=dict(value_maps={'status': {'picked up': 'completed', 'void': 'cancelled'}}))
        p.mappings['book'].columns['source']['Outcome'].semantic = 'status'
        tables, d = build(p, {'source': pd.DataFrame({
            'ID': ['A', '', 'B', 'C'], 'Outcome': ['picked up', None, 'void', 'unknown'],
            'Qty': [1, 2, 1, 1]})})
        self.assertEqual(tables['orders']['status'].tolist(), ['completed', 'cancelled', 'unknown'])
        self.assertEqual(d['status_layers'], {'value_map': 2, 'unresolved': 1})
        self.assertFalse(validate(p, tables, d)['passed'])

    def test_numeric_extra_status_hint_does_not_promote_money(self):
        p = profile({'ID': 'order_id', 'Discount': 'extra', 'Qty': 'qty', 'State': 'status'})
        p.mappings['book'].columns['source'].pop('State')
        hint = p.mappings['book'].columns['source']['Discount']
        hint.semantic, hint.kind = 'status', 'money'
        tables, d = build(p, {'source': pd.DataFrame({
            'ID': ['A', ''], 'Discount': ['10,000', None], 'Qty': [1, 2]})})
        self.assertEqual(tables['orders']['status'].tolist(), ['completed'])
        self.assertEqual(tables['lines']['x_discount'].dropna().tolist(), [10000])
        self.assertTrue(validate(p, tables, d)['passed'])
        # A real unknown canonical status must still fail validation.
        p.mappings['book'].columns['source']['Discount'].field = 'status'
        tables, d = build(p, {'source': pd.DataFrame({
            'ID': ['A'], 'Discount': ['10,000'], 'Qty': [1]})})
        self.assertFalse(validate(p, tables, d)['passed'])

    def test_nullable_line_numbers_save_without_nan_integer_cast(self):
        from canon.builder import coerce_schema, save_tables, load_tables
        import tempfile
        frame = pd.DataFrame({'order_id': ['A'] * 6,
                              'line_no': [1, None, float('nan'), 2.5, float('inf'), '3']})
        stored = coerce_schema(frame, 'lines')
        self.assertEqual(stored['line_no'].dropna().tolist(), [1, 3])
        self.assertEqual(str(stored['line_no'].dtype), 'Int64')
        with tempfile.TemporaryDirectory() as folder:
            save_tables({'lines': stored}, {}, profile({'Qty': 'qty'}), folder)
            tables, _ = load_tables(folder)
            self.assertEqual(tables['lines']['line_no'].dropna().tolist(), [1, 3])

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

    def test_money_shorthand_and_grouping_override_decimal_hint(self):
        from canon.builder import number
        for text, expected in [('1tr270', 1270000), ('12tr500', 12500000),
                               ('5tr520', 5520000), ('10tr750', 10750000),
                               ('1tr5', 1500000), ('2tr', 2000000), ('-1tr5', -1500000),
                               ('2 nghìn', 2000), ('3 ngàn', 3000), ('4k VNĐ', 4000),
                               ('1,540,000', 1540000), ('26,173,000', 26173000),
                               ('1.270.000đ', 1270000), ('1,5 triệu VND', 1500000)]:
            with self.subTest(text=text):
                self.assertEqual(number(text, decimal=','), expected)

    def test_mixed_dates_with_format_hint_and_source_period(self):
        from canon.builder import parse_date, source_period
        from canon.profile import Column
        hint = Column(field='order_date', description='', date_format='%d/%m/%Y')
        values = ['01/06/2025', '2025-06-02', '3 thg 6 2025', 45812,
                  pd.Timestamp('2025-06-05'), '06-06-2025']
        self.assertTrue(all(parse_date(v, hint) is not None for v in values))
        self.assertEqual(source_period('ledger.xlsx::T05-2025'), (2025, 5))
        self.assertIsNone(parse_date('1/6', year=2025, month=5))
        hint.date_format = '%d/%m'
        self.assertEqual(parse_date('1/5', hint, year=2025, month=5).year, 2025)
        self.assertIsNone(parse_date('1/5', hint))
        p = profile({'Date': 'order_date'})
        p.tables[0].sources[0].name = 'ledger.xlsx::T05-2025'
        p.mappings['book'].columns['ledger.xlsx::T05-2025'] = p.mappings['book'].columns.pop('source')
        tables, d = build(p, {'ledger.xlsx::T05-2025': pd.DataFrame({'Date': ['1/5', '31/5']})})
        self.assertEqual(tables['orders']['order_date'].dt.year.tolist(), [2025, 2025])
        self.assertEqual(next(m for m in d['parse'] if m.get('field') == 'order_date')['parsed'], 2)

    def test_status_layers_and_malformed_maps(self):
        from canon.profile import Rules
        rules = Rules.model_validate(dict(value_maps={'status': {'completed': ['done']}, 'đã hủy': []}))
        self.assertEqual(rules.value_maps['status'], {'done': 'completed'})
        p = profile({'State': 'status', 'Memo': 'note', 'Qty': 'qty'},
                    rules=dict(value_maps={'status': {'done': 'completed'}, 'đã hủy': []},
                               return_methods=['negative_qty']))
        data = pd.DataFrame({'State': ['done', 'KHÁCH HỦY', 'hoan tra', 'van chuyen', 'OK', None, None],
                             'Memo': ['', '', '', '', '', '', 'routine'], 'Qty': [-1, 1, 1, 1, 1, -1, 1]})
        tables, d = build(p, {'source': data})
        self.assertEqual(tables['orders']['status'].tolist(),
                         ['returned', 'cancelled', 'returned', 'delivering', 'completed', 'returned', 'completed'])
        self.assertEqual(d['status_layers'], dict(lexicon=4, return_detection=2, default=1))

    def test_schema_coercion_handles_mixed_and_all_null_columns(self):
        from canon.builder import coerce_schema, save_tables, load_tables
        import tempfile
        frame = pd.DataFrame({'factor_to_base': ['1,500', 2.5, None],
                              'product': [1, 'p', None], 'x_unknown': [2.5, 'returned', None]})
        stored = coerce_schema(frame, 'unit_conversions')
        self.assertEqual(str(stored['factor_to_base'].dtype), 'Float64')
        self.assertEqual(stored['factor_to_base'].dropna().tolist(), [1500, 2.5])
        self.assertEqual(str(stored['x_unknown'].dtype), 'string')
        mixed = coerce_schema(pd.DataFrame({'status': [None, 1.0, 'returned']}), 'orders')
        self.assertEqual(str(mixed['status'].dtype), 'string')
        self.assertEqual(mixed['status'].dropna().tolist(), ['1.0', 'returned'])
        try:
            import pyarrow
        except ImportError:
            return
        with tempfile.TemporaryDirectory() as folder:
            save_tables({'unit_conversions': frame}, {}, profile({'Qty': 'qty'}), folder)
            tables, _ = load_tables(folder)
            self.assertEqual(tables['unit_conversions']['factor_to_base'].dropna().tolist(), [1500, 2.5])

    def test_all_null_numeric_status_accepts_string_fallbacks(self):
        from canon.builder import _statuses
        frame = pd.DataFrame({'status': [float('nan')] * 3, 'note': ['trả hàng', '', 'đang giao']})
        _statuses(frame, None)
        self.assertEqual(frame['status'].tolist(), ['returned', 'completed', 'delivering'])
        self.assertEqual(frame['_status_layer'].tolist(), ['lexicon', 'default', 'lexicon'])
