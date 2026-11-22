"""Prompt size and constrained generation regressions; no model or large tables."""
import json
from pathlib import Path
import unittest

from engine import Shop, QuerySpec
from pipeline.prompt import (Retriever, summarize, compact, build_messages, request_schema,
                             rule_sections, rule_rows, render_summary, TIME_SUMMARY, PROMPT_BUDGET)
from scripts.common import DATA_ROOT


class PromptTests(unittest.TestCase):
    def shop(self):
        return Shop(dict(
            orders=[dict(order_id='o', order_date='2026-05-01', status='completed',
                         customer_name='SECRET_CUSTOMER', payment_method='cash', channel='online',
                         customer_group='retail')],
            lines=[dict(order_id='o', product_id='p', qty_base=1, line_amount=100)],
            products=[dict(product_id=str(i), name='SECRET_PRODUCT'+str(i), category='category'+str(i),
                           base_unit='unit', size='M', brand='brand'+str(i),
                           active_ingredient='ingredient'+str(i), x_raw='SECRET_RAW') for i in range(1000)]),
            as_of='2026-05-25', metadata={'confidence': {'huge': 'x'*50000}})

    def question(self):
        return dict(id='q', question='Doanh thu theo hoạt chất tháng này?', as_of_date='2026-05-25')

    def exemplars(self):
        spec = QuerySpec(measure='revenue', period={'kind':'this_month'}).model_dump(mode='json')
        return Retriever([dict(id=str(i), split='train', question='Doanh thu tháng này?',
                               as_of='2026-05-25', spec=spec, capabilities={'confidence':'x'*50000},
                               provenance='x'*50000) for i in range(8)])

    def test_summary_is_bounded_and_entity_free(self):
        summary = summarize(self.shop())
        text = render_summary(summary)
        self.assertLessEqual(len(text), 1500)
        for secret in ('SECRET_PRODUCT', 'SECRET_CUSTOMER', 'SECRET_RAW', 'confidence', 'x_raw'):
            self.assertNotIn(secret, text)
        self.assertEqual(summary['tables']['products']['rows'], 1000)
        self.assertIn('name', summary['tables']['products']['fields'])
        self.assertEqual(summary['values']['brand']['total'], 1000)
        self.assertEqual(summary['values']['category']['total'], 1000)
        self.assertTrue(all(len(v['values']) <= 15 for v in summary['values'].values()))
        self.assertNotIn('unit', summary['values'])

    def test_request_schema_and_catalog_share_capabilities(self):
        shop = self.shop()
        summary = summarize(shop)
        schema = request_schema(summary)
        measures = schema['properties']['measure']['enum']
        self.assertIn('revenue', measures)
        self.assertIn('unanswerable', measures)
        self.assertNotIn('cogs', measures)
        self.assertNotIn('stock_at_end', measures)
        self.assertNotIn('other_tables', measures)
        dims = schema['$defs']['Filter']['properties']['dim']['enum']
        self.assertIn('product', dims)
        self.assertIn('customer', dims)
        self.assertNotIn('supplier', dims)
        self.assertEqual(schema['properties']['group_by']['anyOf'][0]['items']['enum'], dims)
        rank = schema['$defs']['Rank']['properties']['by']['anyOf']
        self.assertIn('revenue', rank[0]['enum'])
        self.assertIn('product', rank[0]['enum'])
        self.assertEqual(rank[1], {'type':'null'})
        self.assertNotIn('enum', QuerySpec.model_json_schema()['properties']['measure'])
        messages = build_messages(self.question(), shop, '', summary=summary)
        self.assertIn('revenue: ', messages[0]['content'])
        self.assertNotIn('cogs: ', messages[0]['content'])

    def test_row_retrieval_and_industry_gating(self):
        rulebook = ('## 1. Sales\n| Luật | Mặc định |\n|---|---|\n' +
                    '\n'.join(f'| Rule {i} | generic {i} |' for i in range(20)) +
                    '\n| Lãi gộp | doanh thu trừ giá vốn |\n'
                    '## 2. Thời gian\nTIME_NOT_COPIED\n'
                    '## 6. Theo ngành\n### Nhà thuốc\n| Luật | Mặc định |\n'
                    '| Thuốc kê đơn | PHARMACY_ONLY |\n'
                    '### Cà phê\n| Size M | COFFEE_ONLY |\n'
                    '### Vật liệu xây dựng\n- CONSTRUCTION_ONLY')
        summary = summarize(self.shop())
        result = rule_sections(rulebook, summary, 'lai gop gia von')
        self.assertIn('[1. Sales] Lãi gộp:', result)
        self.assertIn('PHARMACY_ONLY', result)
        self.assertIn('COFFEE_ONLY', result)
        self.assertNotIn('CONSTRUCTION_ONLY', result)
        self.assertNotIn('TIME_NOT_COPIED', result)
        self.assertEqual(result, rule_sections(rulebook, summary, 'lãi gộp giá vốn'))
        self.assertLessEqual(sum(line.startswith('[1. Sales]') for line in result.splitlines()), 8)
        self.assertNotIn('|---|', result)
        self.assertLessEqual(len(TIME_SUMMARY), 1200)
        self.assertTrue(any(r[0]=='6. Theo ngành / Nhà thuốc' for r in rule_rows(rulebook)))

    def test_generic_industry_keywords_without_shop_ids(self):
        cases = [('Nhà thuốc', 'lots', [], {}),
                 ('Vật liệu xây dựng', 'deliveries', [], {}),
                 ('Cà phê', 'products', ['size'], {'size': {'values':['M'], 'total':1}}),
                 ('Cửa hàng điện thoại', 'lines', ['imei'], {}),
                 ('Sửa xe', 'other_repair_tickets', [], {}),
                 ('Mẹ & bé', 'customers', ['loyalty_points'], {})]
        for title,role,fields,values in cases:
            with self.subTest(title=title):
                summary = dict(tables={role:dict(rows=1, fields=fields)}, values=values)
                rulebook = '## 6. Theo ngành\n### '+title+'\n- MATCHED_INDUSTRY_RULE'
                self.assertIn('MATCHED_INDUSTRY_RULE', rule_sections(rulebook, summary, ''))
        summary = dict(tables={'products':dict(rows=1,fields=['size'])},
                       values={'size':dict(values=['XL'],total=1)})
        self.assertNotIn('COFFEE_RULE', rule_sections(
            '## 6. Theo ngành\n### Cà phê\n- COFFEE_RULE', summary, ''))

    def test_real_train_rulebook_budget_and_compact_six_exemplars(self):
        path = DATA_ROOT/'train/rulebook.md'
        if not path.exists():
            self.skipTest('real train rulebook is not installed')
        messages = build_messages(self.question(), self.shop(), path.read_text(encoding='utf-8-sig'),
                                  self.exemplars())
        size = sum(len(m['content']) for m in messages)
        self.assertLessEqual(size, PROMPT_BUDGET)
        user = json.loads(messages[1]['content'])
        self.assertEqual(len(user['exemplars']), 6)
        self.assertEqual(set(user['exemplars'][0]), {'question','as_of','spec'})
        self.assertNotIn('provenance', messages[1]['content'])
        self.assertEqual(messages[1]['content'], compact(user))
        self.assertIn(TIME_SUMMARY, messages[0]['content'])

    def test_budget_fails_before_request_is_sent(self):
        question = self.question()
        question['question'] = 'x'*PROMPT_BUDGET
        with self.assertRaisesRegex(AssertionError, 'Prompt budget exceeded'):
            build_messages(question, self.shop(), '')


if __name__ == '__main__':
    unittest.main()
