"""Offline end-to-end contract: handwritten profiles, raw fixtures, fake Qwen."""
import asyncio
import contextlib
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import weakref
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from canon.builder import build, build_shop, extra_names, load_tables, number, parse_date, save_tables
from canon.profile import Column, Mapping, Profile, Rules
from canon.profiler import collect_stage, compact_context, load_profile, majority, prepare_stage, save_profile, source_groups
from canon.run import main
from canon.schema import Order, TABLES
from canon.validate import validate, write_report
from llm.remote_runner import run_batch
from llm.batch import write_jsonl
from scripts.common import read_jsonl
from scripts.inventory import build_inventory, compact_inventory, load_inventory, read_shop


class CanonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.artifacts = self.root / 'artifacts'
        self.inventory_dir = self.artifacts / 'inventory'
        self.inventory_dir.mkdir(parents=True)
        self.fixtures, self.inventories, self.folders = {}, {}, {}
        for path in sorted((ROOT / 'tests/fixtures/shop_profiler').glob('*.json')):
            fixture = json.loads(path.read_text())
            profile = Profile.model_validate(fixture['profile'])
            self.fixtures[profile.shop] = profile
            folder = self.root / 'train/data' / profile.shop
            folder.mkdir(parents=True)
            self.folders[profile.shop] = folder
            for name, rows in fixture['sources'].items():
                with (folder / name).open('w', newline='') as stream:
                    csv.writer(stream).writerows(rows)
            (folder / 'README.md').write_text('Synthetic fixture. ' + json.dumps(fixture['profile'], ensure_ascii=False))
            inventory = build_inventory('train', folder)
            target = self.inventory_dir / f'{profile.shop}.json'
            target.write_text(json.dumps(compact_inventory(inventory), ensure_ascii=False))
            self.inventories[profile.shop] = load_inventory(target)

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return main(['stage', *args, '--artifacts', str(self.artifacts), '--data-root', str(self.root)])

    def fake(self, repairs=None):
        async def complete(request):
            shop, kind, key, variant = json.loads(request['id'])
            self.assertEqual(request['max_tokens'], 8192)
            self.assertEqual(request['temperature'], .6)
            self.assertEqual(request['extra']['top_p'], .95)
            self.assertEqual(request['extra']['top_k'], 20)
            self.assertTrue(request['extra']['chat_template_kwargs']['enable_thinking'])
            self.assertIn('json', request['extra']['structured_outputs'])
            self.assertNotIn('guided_json', request['extra'])
            profile = self.fixtures[shop]
            if kind == 'A':
                result = dict(tables=[t.model_dump() for t in profile.tables])
                names = {s['name']: g['name'] for g in source_groups(self.inventories[shop]['sources']) for s in g['members']}
                for table in result['tables']:
                    table['sources'] = list({names[s['name']]: dict(s, name=names[s['name']]) for s in table['sources']}.values())
            elif kind == 'B':
                table, source = key
                members = [s for s in self.inventories[shop]['sources'] if s['name'] in profile.mappings[table].columns]
                member = next(g['members'][0]['name'] for g in source_groups(members) if g['name'] == source)
                result = dict(columns={source: {k: v.model_dump() for k, v in profile.mappings[table].columns[member].items()}})
            elif kind == 'C':
                result = dict(rules={key: profile.rules.get(key, {}).model_dump() if key in profile.rules else {}})
                context = json.loads(request['messages'][1]['content'])
                maps = result['rules'][key].setdefault('value_maps', {})
                for column in context['values']:
                    mapping = maps.setdefault(column['field'], {})
                    for value in column['values']:
                        mapping.setdefault(value, value)
            elif kind == 'D':
                result = profile.units.model_dump()
            elif kind == 'E':
                result = profile.date_range.model_dump()
            else:
                result = repairs[shop]
            choices = []
            for i in range(request['n']):
                value = json.loads(json.dumps(result))
                if kind == 'B' and variant == 'sample' and i == 0:
                    # One disagreeing leaf, three matching leaves; must vote per field.
                    next(iter(value['columns'][key[1]].values()))['dayfirst'] = False
                choices.append(dict(index=i, message=dict(content=json.dumps(value), reasoning_content='offline reasoning')))
            return dict(choices=choices, usage={})
        return complete

    def run_fake_stage(self, stage, repairs=None):
        folder = self.artifacts / 'profiler' / stage
        with contextlib.redirect_stdout(io.StringIO()):
            state = asyncio.run(run_batch(folder / 'batch', folder / 'responses.jsonl', complete=self.fake(repairs), retries=0))
        self.assertEqual(state['failed'], 0)
        self.assertEqual(state['completed'], state['total'])
        self.assertTrue((folder / 'progress.log').exists())

    def test_three_shops_fake_llm_stage_cli_end_to_end(self):
        for stage in ('A', 'B', 'C'):
            self.cli(stage)
            requests = read_jsonl(self.artifacts / 'profiler' / stage / 'requests.jsonl')
            self.assertEqual({json.loads(k)[0] for k in requests}, set(self.fixtures))
            self.run_fake_stage(stage)
            self.cli(stage, '--collect')
        self.cli('build')
        self.cli('validate')
        split, d = load_tables(self.artifacts / 'canon/fixture_split')
        self.assertEqual(len(split['orders']), 2)
        self.assertEqual(len(split['lines']), 2)
        self.assertEqual(d['duplicate_lines_removed'], 1)
        self.assertEqual(split['lines']['qty_base'].tolist(), [2, 2])
        self.assertEqual(split['orders']['goods_total'].tolist(), [38000, 38000])
        self.assertEqual(split['orders']['customer_phone'].iloc[0], '001234')
        self.assertTrue(split['orders']['is_walkin'].iloc[1])
        self.assertEqual(split['lines']['extra'].iloc[0]['x_memo'], 'keep me')
        self.assertEqual(split['other:repairs']['x_issue'].iloc[0], 'screen')
        profile = load_profile(self.artifacts / 'profiles/fixture_split.json')
        self.assertIn(.75, profile.confidence.values())
        self.assertEqual(profile.extra_columns['repairs']['x_issue'], 'Reported fault')
        manifest = json.loads((self.artifacts / 'canon/fixture_split/manifest.json').read_text())
        self.assertFalse(manifest['capabilities']['lots'])
        self.assertNotIn('lots', split)
        chain, _ = load_tables(self.artifacts / 'canon/fixture_chain')
        self.assertEqual(chain['lines']['product_id'].iloc[0], 'P2')
        self.assertEqual(chain['lines']['qty_base'].iloc[0], 25)
        self.assertEqual(str(chain['orders']['order_date'].iloc[0].date()), '2025-01-01')
        returned, _ = load_tables(self.artifacts / 'canon/fixture_returns')
        self.assertEqual(returned['orders']['status'].tolist(), ['returned', 'returned', 'returned', 'completed'])
        self.assertEqual(returned['lines']['order_id'].tolist()[:2], ['C1', 'C1'])
        self.assertEqual(returned['lines']['returned_qty'].tolist()[0], 1)
        self.assertEqual(returned['lines']['returned_qty'].tolist()[3], 1)
        for shop in self.fixtures:
            report = json.loads((self.artifacts / 'profiles' / f'{shop}.report.json').read_text())
            self.assertTrue(report['passed'])
            self.assertTrue((self.artifacts / 'profiles' / f'{shop}.report.md').exists())

    def test_parsers_and_schema(self):
        for text, expected in [('38,000', 38000), ('38.000', 38000), ('1,5', 1.5),
                               ('1.234,50đ', 1234.5), ('38 k', 38000), ('(2.000)', -2000)]:
            self.assertEqual(number(text), expected)
        self.assertEqual(number('1,000', ','), 1000)
        self.assertEqual(number('1 bao 25kg', quantity=True), 1)
        for text in ['junk', '=SUM(A1)', '3bad', 'nan']:
            self.assertIsNone(number(text))
        self.assertIsNone(parse_date('01/06'))
        self.assertIsNone(parse_date('31/02/2025'))
        self.assertEqual(str(parse_date('01/06', year=2025).date()), '2025-06-01')
        self.assertEqual(str(parse_date('1 thg 6 2025').date()), '2025-06-01')
        self.assertEqual(str(parse_date(pd.Timestamp('2025-06-01')).date()), '2025-06-01')
        self.assertEqual(Order(order_id='1', status='completed').status, 'completed')
        for model in TABLES.values():
            self.assertTrue(model.model_json_schema())
        self.assertNotEqual(extra_names(['Memo!', 'Memo?'])['Memo!'], extra_names(['Memo!', 'Memo?'])['Memo?'])

    def test_validation_numbers_and_one_repair_round(self):
        shop = 'fixture_split'
        profile = self.fixtures[shop].model_copy(deep=True)
        profile.mappings['items'].columns['items_1.csv']['Each'].decimal = ','
        profile.rules['sales'].value_maps['status']['done'] = 'unknown'
        # Bad mapping causes a status failure, and a single repair restores it.
        profile.mappings['items'].columns['items_1.csv']['Each'].decimal = 'auto'
        tables, diagnostics = build_shop(profile, self.folders[shop], self.artifacts / 'canon' / shop)
        report = validate(profile, tables, diagnostics)
        self.assertFalse(report['passed'])
        failure = next(c for c in report['checks'] if c['name'] == 'status_coverage')
        self.assertEqual((failure['matched'], failure['total']), (0, 2))
        self.assertTrue(failure['examples'])
        write_report(report, self.artifacts / 'profiles' / f'{shop}.report.md')
        save_profile(profile, self.artifacts / 'profiles' / f'{shop}.json')
        self.cli('repair', '--shops', shop)
        repair = dict(mappings={}, rules={k: v.model_dump() for k, v in self.fixtures[shop].rules.items()},
                      units=profile.units.model_dump(), date_range=profile.date_range.model_dump())
        self.run_fake_stage('repair', {shop: repair})
        self.cli('repair', '--shops', shop, '--collect')
        repaired = load_profile(self.artifacts / 'profiles' / f'{shop}.json')
        self.assertEqual(repaired.repair_rounds, 1)
        self.assertTrue(json.loads((self.artifacts / 'profiles' / f'{shop}.report.json').read_text())['passed'])
        with self.assertRaises(ValueError):
            self.cli('repair', '--shops', shop, '--collect')
        with self.assertRaises(ValueError):
            prepare_stage('repair', {shop: self.inventories[shop]}, {shop: repaired}, self.root / 'again', reports={shop: report})

    def test_missing_outputs_no_partial_mutation_and_reference_ties(self):
        self.cli('A')
        self.run_fake_stage('A')
        path = self.artifacts / 'profiler/A/responses.jsonl'
        path.write_text('\n'.join(path.read_text().splitlines()[:-1]) + '\n')
        self.cli('A', '--collect')
        profile = load_profile(self.artifacts / 'profiles/fixture_split.json')
        self.assertEqual(profile.confidence['A/""/@unparseable'], 1)
        # Removing both requests for one shop leaves zero usable samples.
        rows = list(read_jsonl(path).values())
        rows[0]['choices'] = []
        rows[1]['choices'] = []
        write_jsonl(path, rows)
        before = {p.name: p.read_text() for p in (self.artifacts / 'profiles').glob('*.json')}
        with self.assertRaisesRegex(ValueError, 'zero samples parse'):
            self.cli('A', '--collect')
        self.assertEqual(before, {p.name: p.read_text() for p in (self.artifacts / 'profiles').glob('*.json')})
        result, confidence = majority([dict(a=1, b=2), dict(a=1, b=3), dict(a=4, b=3), dict(a=4, b=3)])
        self.assertEqual(result, dict(a=4, b=3))
        self.assertEqual(confidence, {'/a': .5, '/b': .75})

    def test_field_votes_align_lists_and_omit_minority_tables(self):
        samples = [dict(tables=[dict(name='main', role='orders'), dict(name='optional', role='stock')]),
                   dict(tables=[dict(name='main', role='orders')]),
                   dict(tables=[dict(name='main', role='orders')]),
                   dict(tables=[dict(name='main', role='orders')])]
        result, _ = majority(samples)
        self.assertEqual(result['tables'], [dict(name='main', role='orders')])
        units = [dict(conversions=[dict(product='P', unit='box', factor_to_base=f, parent_unit='piece')])
                 for f in [2, 2, 3, 2]]
        result, confidence = majority(units)
        self.assertEqual(result['conversions'][0]['factor_to_base'], 2)
        self.assertIn(.75, confidence.values())

    def test_collect_skips_bad_samples_and_rejects_zero_without_mutation(self):
        self.cli('A')
        self.run_fake_stage('A')
        folder = self.artifacts / 'profiler/A'
        responses = read_jsonl(folder / 'responses.jsonl')
        shop = 'fixture_split'
        sample_id = json.dumps([shop, 'A', '', 'sample'], separators=(',', ':'))
        reference_id = json.dumps([shop, 'A', '', 'reference'], separators=(',', ':'))
        responses[sample_id]['choices'][0] = '<think>cut off'
        responses[sample_id]['choices'][1] = '{"tables":'
        responses[reference_id]['choices'] = ['<think>reason</think>Here is the JSON:\n```json\n' + responses[sample_id]['choices'][2] + '\n```']
        write_jsonl(folder / 'responses.jsonl', responses.values())
        updated = collect_stage(folder / 'requests.jsonl', folder / 'responses.jsonl', self.fixtures, self.inventories)
        self.assertEqual(updated[shop].confidence['A/""/@unparseable'], 2)
        expected = {s['name'] for s in self.inventories[shop]['sources']}
        self.assertEqual({s.name for t in updated[shop].tables for s in t.sources}, expected)
        responses[reference_id]['choices'] = ['invalid']
        write_jsonl(folder / 'responses.jsonl', responses.values())
        # A remaining stochastic sample suffices even when reference cannot parse.
        collect_stage(folder / 'requests.jsonl', folder / 'responses.jsonl', self.fixtures, self.inventories)
        responses[sample_id]['choices'] = ['invalid'] * 3
        write_jsonl(folder / 'responses.jsonl', responses.values())
        before = {k: v.model_dump() for k, v in self.fixtures.items()}
        with self.assertRaisesRegex(ValueError, 'zero samples parse'):
            collect_stage(folder / 'requests.jsonl', folder / 'responses.jsonl', self.fixtures, self.inventories)
        self.assertEqual(before, {k: v.model_dump() for k, v in self.fixtures.items()})

    def test_cde_lenient_labels_partial_rules_bad_and_missing_samples(self):
        from canon.profiler import requests_for
        shop, table = 'fixture_split', 'logical_sales'
        context = dict(table=dict(name=table, role='orders', sources=[dict(name='Đơn Hàng.csv')]),
                       values=[dict(field='status', semantic='status', values=['done', 'void'])])
        requests = []
        for kind in ('C', 'D', 'E'):
            requests.extend(requests_for(shop, kind, table if kind == 'C' else '', context))
        # Existing cloud artifacts still use the legacy reference ID.
        for row in requests:
            row['id'] = row['id'].replace('reference', 'greedy')
        folder = self.root / 'lenient-cde'
        folder.mkdir()
        write_jsonl(folder / 'requests.jsonl', requests)
        responses = []
        for row in requests:
            kind, variant = json.loads(row['id'])[1::2]
            if kind == 'C':
                choices = ([json.dumps(dict(rules={'  DON   HANG.CSV  ': dict(value_maps={'status': {'done': 'completed'}})})),
                            json.dumps(dict(rules={'model label': dict(fill_down=['order_id'])})),
                            json.dumps(dict(rules={table: dict(value_maps={'status': {'done': 'invalid'}})}))]
                           if variant == 'sample' else ['truncated'])
            elif kind == 'D':
                if variant == 'greedy':
                    continue  # Missing generation is counted, not fatal.
                choices = ['bad', '{"conversions":[{"product":"P"}]}', '{"quantities_are_base":true}']
            else:
                choices = (['bad', '{"first":"2026-12-01","last":"2026-01-01"}',
                            '{"first":"2026-01-01","last":"2026-12-01"}']
                           if variant == 'sample' else ['bad'])
            responses.append(dict(id=row['id'], choices=choices))
        write_jsonl(folder / 'responses.jsonl', responses)
        from canon.profiler import _rules_sample
        from canon.profile import Values
        normalized = _rules_sample(Values.model_validate(dict(rules={
            '  DON   HANG.CSV  ': dict(fill_down=['order_id']),
            'unrelated': dict()})).model_dump(), requests[0], table)
        self.assertEqual(normalized['rules'][table]['fill_down'], ['order_id'])
        split = _rules_sample(Values.model_validate(dict(rules={
            'value_maps': dict(value_maps={'status': {'done': 'completed'}}),
            'fill_down': dict(fill_down=['order_id'])})).model_dump(), requests[0], table)
        self.assertEqual(split['rules'][table]['value_maps']['status'], {'done': 'completed'})
        self.assertEqual(split['rules'][table]['fill_down'], ['order_id'])
        before = self.fixtures[shop].model_dump()
        updated = collect_stage(folder / 'requests.jsonl', folder / 'responses.jsonl',
                                {shop: self.fixtures[shop]}, self.inventories)[shop]
        self.assertEqual(updated.rules[table].fill_down, ['order_id'])
        self.assertEqual(updated.confidence[f'C/{json.dumps(table)}/@unparseable'], 2)
        self.assertEqual(updated.confidence[f'C/{json.dumps(table)}/value_maps/status/@coverage'], 0)
        self.assertEqual(updated.confidence['D/""/@unparseable'], 3)
        self.assertEqual(updated.confidence['E/""/@unparseable'], 3)
        self.assertTrue(updated.units.quantities_are_base)
        self.assertEqual(before, self.fixtures[shop].model_dump())
        for row in responses:
            if json.loads(row['id'])[1] == 'C':
                row['choices'] = ['bad'] * len(row['choices'])
        write_jsonl(folder / 'responses.jsonl', responses)
        with self.assertRaisesRegex(ValueError, 'zero samples parse'):
            collect_stage(folder / 'requests.jsonl', folder / 'responses.jsonl',
                          {shop: self.fixtures[shop]}, self.inventories)
        self.assertEqual(before, self.fixtures[shop].model_dump())

    def test_b_cli_loads_raw_frames_only_for_header_corrections(self):
        for shop, profile in self.fixtures.items():
            save_profile(profile, self.artifacts / 'profiles' / f'{shop}.json')
        with patch('canon.run.read_shop', wraps=read_shop) as read:
            self.cli('B')
            read.assert_not_called()
        profile = self.fixtures['fixture_split'].model_copy(deep=True)
        profile.tables[0].sources[0].header_row = 2
        save_profile(profile, self.artifacts / 'profiles' / f'{profile.shop}.json')
        with patch('canon.run.read_shop', wraps=read_shop) as read:
            self.cli('B')
            read.assert_called_once_with(self.folders[profile.shop])

    def test_c_preparation_releases_frames_between_shops(self):
        previous, loaded = [], []

        def load(shop):
            if previous:
                self.assertIsNone(previous[-1]())
            frames = read_shop(self.folders[shop])
            previous.append(weakref.ref(next(iter(frames.values()))))
            loaded.append(shop)
            return frames

        path = prepare_stage('C', self.inventories, self.fixtures, self.root / 'lazy-c', frames=load)
        self.assertEqual(loaded, list(self.inventories))
        self.assertIsNone(previous[-1]())
        self.assertEqual(len(read_jsonl(path)), sum(2 * (len(p.tables) + 2) for p in self.fixtures.values()))

    def test_group_normalization_order_rows_and_mapping_expansion(self):
        shop = 'fixture_split'
        inventory = json.loads(json.dumps(self.inventories[shop]))
        members = [s for s in inventory['sources'] if s['name'].startswith('items_')]
        self.assertEqual(len(members), 2)
        original = members[1]['columns']
        renamed = ['  ' + c.upper() + '  ' for c in original]
        members[1]['columns'] = list(reversed(renamed))
        members[1]['column_stats'] = {new: members[1]['column_stats'][old] for old, new in zip(original, renamed)}
        inventory['sources'] = members
        grouped = source_groups(members)
        self.assertEqual(grouped, source_groups(list(reversed(members))))
        self.assertEqual(len(grouped), 1)
        context = compact_context(inventory)['sources']
        self.assertEqual(len(context), 1)
        self.assertEqual(context[0]['n_rows'], sum(s['n_rows'] for s in members))
        self.assertEqual(context[0]['member_count'], 2)
        profile = self.fixtures[shop].model_copy(deep=True)
        profile.tables = [t for t in profile.tables if t.name == 'items']
        folder = self.root / 'grouped'
        path = prepare_stage('B', {shop: inventory}, {shop: profile}, folder)
        requests = read_jsonl(path)
        self.assertEqual(len(requests), 2)  # sample + reference for the entire group
        group_name = grouped[0]['name']
        mapping = profile.mappings['items'].columns['items_1.csv']
        answer = json.dumps(dict(columns={group_name: {c: hint.model_dump() for c, hint in mapping.items()}}))
        write_jsonl(folder / 'responses.jsonl', [dict(id=k, choices=[answer] * row['n']) for k, row in requests.items()])
        collected = collect_stage(path, folder / 'responses.jsonl', {shop: profile}, {shop: inventory})[shop]
        expanded = collected.mappings['items'].columns
        self.assertEqual(set(expanded['items_2.csv']), set(renamed))
        for old, new in zip(original, renamed):
            self.assertEqual(expanded['items_2.csv'][new], mapping[old])

        def answer_for(name, columns=None):
            return json.dumps(dict(columns={name: columns if columns is not None else
                                           {c: h.model_dump() for c, h in mapping.items()}}))

        rows = list(requests.values())
        sample, reference = rows
        # Resolve labels before voting, including an unrelated single label whose
        # identity comes from the request. Reject an incomplete column mapping.
        write_jsonl(folder / 'responses.jsonl', [
            dict(id=sample['id'], choices=[answer_for('  ITEMS_2.CSV  '),
                                          answer_for('model chosen label'),
                                          answer_for(group_name, {})]),
            dict(id=reference['id'], choices=[answer_for(group_name.upper())])])
        collected = collect_stage(path, folder / 'responses.jsonl', {shop: profile}, {shop: inventory})[shop]
        self.assertEqual(collected.mappings['items'].columns, expanded)
        self.assertEqual(collected.confidence[f'B/{json.dumps(["items", group_name])}/@unparseable'], 1)
        # Accent/case/whitespace aliases also resolve when several labels occur;
        # conflicting or unrelated multi-source answers are unusable.
        request = dict(sample, source_groups={group_name: {'Đơn Hàng.csv': original}})
        from canon.profiler import _mapping_sample
        sample_answer = json.loads(answer_for('  DON   HANG.CSV '))
        sample_answer['columns']['unrelated.csv'] = {}
        normalized = _mapping_sample(sample_answer, request, group_name)
        self.assertEqual(set(normalized['columns']), {group_name})
        write_jsonl(folder / 'responses.jsonl', [
            dict(id=sample['id'], choices=[answer_for(group_name)]),
            dict(id=reference['id'], choices=[])])
        collected = collect_stage(path, folder / 'responses.jsonl', {shop: profile}, {shop: inventory})[shop]
        self.assertEqual(collected.confidence[f'B/{json.dumps(["items", group_name])}/@unparseable'], 3)
        write_jsonl(folder / 'responses.jsonl', [dict(id=row['id'], choices=[answer_for(group_name, {})] * row['n'])
                                               for row in rows])
        before = profile.model_dump()
        with self.assertRaisesRegex(ValueError, 'zero samples parse'):
            collect_stage(path, folder / 'responses.jsonl', {shop: profile}, {shop: inventory})
        self.assertEqual(profile.model_dump(), before)

    def test_group_role_expansion_restores_member_years_and_aligns_names(self):
        shop = 'monthly'
        metadata = self.inventories['fixture_split']['sources'][0]
        inventory = dict(readme='', sources=[dict(metadata, name=f'ledger.xlsx::Month 01-{year}') for year in (2025, 2026)])
        folder = self.root / 'monthly'
        path = prepare_stage('A', {shop: inventory}, {}, folder)
        group = source_groups(inventory['sources'])[0]['name']
        responses = []
        for key, request in read_jsonl(path).items():
            choices = []
            for i in range(request['n']):
                name = 'reference' if json.loads(key)[-1] == 'reference' else f'label_{i}'
                choices.append(json.dumps(dict(tables=[dict(name=name, role='other:' + name, sources=[dict(name=group)])])))
            responses.append(dict(id=key, choices=choices))
        write_jsonl(folder / 'responses.jsonl', responses)
        profile = collect_stage(path, folder / 'responses.jsonl', {}, {shop: inventory})[shop]
        self.assertEqual(len(profile.tables), 1)
        self.assertEqual(profile.tables[0].name, 'reference')
        self.assertEqual([s.year for s in profile.tables[0].sources], [2025, 2026])

    def test_optional_object_vote_keeps_required_fields(self):
        samples = [dict(tables=[]), dict(tables=[]),
                   dict(tables=[dict(name='optional', role='stock')]),
                   dict(tables=[dict(name='optional', role='other:snapshot')])]
        result, _ = majority(samples)
        self.assertEqual(result['tables'], [dict(name='optional', role='other:snapshot')])

    def test_source_role_split_keeps_coverage_and_normalizes_legacy_case(self):
        shop = 'split_vote'
        metadata = self.inventories['fixture_split']['sources'][0]
        inventory = dict(readme='', sources=[dict(metadata, name='Ledger.CSV')])
        folder = self.root / 'split_vote'
        path = prepare_stage('A', {shop: inventory}, {}, folder)
        responses = []
        for key, request in read_jsonl(path).items():
            if json.loads(key)[-1] == 'sample':
                choices = [json.dumps(dict(tables=[dict(name=role, role=role, sources=[dict(name='ledger.csv')])]))
                           for role in ('orders', 'products', 'stock')]
            else:
                choices = ['truncated']
            responses.append(dict(id=key, choices=choices))
        write_jsonl(folder / 'responses.jsonl', responses)
        profile = collect_stage(path, folder / 'responses.jsonl', {}, {shop: inventory})[shop]
        self.assertEqual([(t.role, [s.name for s in t.sources]) for t in profile.tables], [('stock', ['Ledger.CSV'])])
        self.assertEqual(profile.confidence['A/""/sources/Ledger.CSV/role'], 1 / 3)
        self.assertEqual(profile.confidence['A/""/@unparseable'], 1)

    def test_full_distinct_values_and_stale_responses_guard(self):
        shop = 'fixture_returns'
        profile = self.fixtures[shop]
        frames = read_shop(self.folders[shop])
        frames['sales.csv'] = pd.concat([frames['sales.csv'].iloc[[0]]] * 30, ignore_index=True)
        frames['sales.csv']['Comment'] = ['note-' + str(i) for i in range(30)]
        folder = self.root / 'distinct'
        prepare_stage('C', {shop: self.inventories[shop]}, {shop: profile}, folder, frames={shop: frames})
        request = next(row for row in read_jsonl(folder / 'requests.jsonl').values()
                       if json.loads(row['id'])[1:3] == ['C', 'sales'])
        context = json.loads(request['messages'][1]['content'])
        notes = next(c for c in context['values'] if c['field'] == 'note')
        self.assertTrue(notes['complete'])
        self.assertEqual(len(notes['values']), 30)
        (folder / 'responses.jsonl').write_text('')
        frames['sales.csv'].loc[0, 'Comment'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'inputs changed'):
            prepare_stage('C', {shop: self.inventories[shop]}, {shop: profile}, folder, frames={shop: frames})

    def test_parse_threshold_is_strict_and_fill_down_does_not_cross_orders(self):
        shop = 'fixture_returns'
        profile = self.fixtures[shop].model_copy(deep=True)
        frames = read_shop(self.folders[shop])
        frames['items.csv'].loc[2, 'Lot ref'] = ''
        profile.rules['items'].fill_down.append('x_lot_ref')
        tables, diagnostics = build(profile, frames)
        self.assertFalse(pd.notna(tables['lines']['x_lot_ref'].iloc[2]))
        diagnostics['parse'].append(dict(table='lines', source='synthetic', column='value', parsed=49, total=50, examples=['bad']))
        report = validate(profile, tables, diagnostics)
        check = next(c for c in report['checks'] if c['name'] == 'parse:synthetic/value')
        self.assertFalse(check['passed'])
        self.assertEqual(check['ratio'], .98)

    def test_flattened_order_extras_and_product_alias_name_join(self):
        profile = Profile.model_validate(dict(shop='flattened', tables=[dict(name='heads',role='orders',sources=[dict(name='flat')]),
                      dict(name='items',role='lines',sources=[dict(name='flat')]),
                      dict(name='catalog',role='products',sources=[dict(name='master')])]))
        profile.mappings = {
            'heads': Mapping(columns={'flat':{'ID':Column(field='order_id',description='ID'),
                      'Name':Column(field='extra',description='Line product'), 'Memo':Column(field='extra',description='Line memo')}}),
            'items': Mapping(columns={'flat':{'ID':Column(field='order_id',description='ID'),
                      'Name':Column(field='product_name',description='Name'), 'Memo':Column(field='extra',description='Line memo')}}),
            'catalog': Mapping(columns={'master':{'Code':Column(field='product_id',description='Code'),
                       'Name':Column(field='name',description='Name'), 'AKA':Column(field='aliases',description='Aliases',list_separator='|')}})}
        profile.rules['heads'] = Rules(default_status='completed')
        frames = {'flat':pd.DataFrame([['X','Alias A','one'],['X','Alias B','two']],columns=['ID','Name','Memo']),
                  'master':pd.DataFrame([['P','Main','Alias A|Alias B']],columns=['Code','Name','AKA'])}
        tables, diagnostics = build(profile, frames)
        self.assertEqual(diagnostics['order_conflicts'], 0)
        self.assertEqual(tables['orders']['x_memo'].iloc[0], ['one','two'])
        self.assertEqual(tables['lines']['product_id'].tolist(), ['P','P'])
        save_tables(tables,diagnostics,profile,self.root / 'flattened')
        loaded, _ = load_tables(self.root / 'flattened')
        self.assertEqual(loaded['orders']['x_memo'].iloc[0], ['one','two'])

    def test_only_exact_source_lines_are_deduplicated(self):
        profile = self.fixtures['fixture_split'].model_copy(deep=True)
        frames = read_shop(self.folders[profile.shop])
        # Same numeric result, distinct source cells: these are not exact duplicates.
        frames['items_1.csv'].loc[1, 'Each'] = '38000'
        tables, diagnostics = build(profile, frames)
        self.assertEqual(len(tables['lines']), 3)
        self.assertEqual(diagnostics['duplicate_lines_removed'], 0)

    def test_raw_value_map_keys_with_whitespace(self):
        profile = self.fixtures['fixture_split'].model_copy(deep=True)
        frames = read_shop(self.folders[profile.shop])
        frames['heads_1.csv'].loc[0, 'State'] = ' done '
        frames['heads_2.csv'].loc[0, 'State'] = ' done '
        profile.rules['sales'].value_maps['status'] = {' done ': 'completed'}
        tables, diagnostics = build(profile, frames)
        self.assertTrue(validate(profile, tables, diagnostics)['passed'])

    def test_failure_checks_unknown_units_joins_dates_arithmetic_parse(self):
        profile = self.fixtures['fixture_split'].model_copy(deep=True)
        frames = read_shop(self.folders[profile.shop])
        frames['items_2.csv'].loc[0, 'U'] = 'unknown'
        frames['items_2.csv'].loc[0, 'SKU'] = 'missing'
        frames['items_2.csv'].loc[0, 'Ticket'] = 'missing'
        frames['items_2.csv'].loc[0, 'Amount'] = 'bad'
        frames['heads_2.csv'].loc[0, 'When'] = '01/01/2026'
        tables, diagnostics = build(profile, frames)
        report = validate(profile, tables, diagnostics)
        failures = {c['name'] for c in report['checks'] if c['passed'] is False}
        self.assertTrue(next(c for c in report['checks'] if c['name'] == 'qty_base_availability')['passed'])
        for name in ['join:lines->products', 'join:lines->orders',
                     'date_range:order_date', 'goods_total_vs_lines', 'parse:items_2.csv/Amount']:
            self.assertIn(name, failures)
        # Missing amounts now derive from recorded qty/price; malformed raw
        # input still fails the independent parse check above.
        self.assertNotIn('line_amount_arithmetic', failures)
        self.assertTrue(next(c for c in report['checks'] if c['name'] == 'join:lines->products')['examples'])

    def test_header_override_fill_boundaries_pickle_and_cycle(self):
        profile = self.fixtures['fixture_split'].model_copy(deep=True)
        frames = read_shop(self.folders[profile.shop])
        original = frames['items_1.csv']
        wrong = pd.DataFrame([list(original.columns)] + original.values.tolist(), columns=['bad' + str(i) for i in range(len(original.columns))])
        wrong.attrs.update(header_row=1, preamble=[], original_columns=list(wrong.columns))
        frames['items_1.csv'] = wrong
        next(t for t in profile.tables if t.name == 'items').sources[0].header_row = 2
        tables, diagnostics = build(profile, frames)
        self.assertEqual(len(tables['lines']), 2)
        # Emulate a no-Arrow environment without retaining Arrow-backed
        # pandas 3 string arrays that cannot be pickled while Arrow is hidden.
        tables = {role: frame.astype(object) for role, frame in tables.items()}
        for frame in tables.values():
            frame.columns = frame.columns.astype(object)
            frame.index = frame.index.astype(object)
        with patch.dict(sys.modules, {'pyarrow': None}):
            manifest = save_tables(tables, diagnostics, profile, self.root / 'pickle')
        self.assertTrue(all(name.endswith('.pkl') for name in manifest['tables'].values()))
        loaded, _ = load_tables(self.root / 'pickle')
        self.assertEqual(loaded['lines']['extra'].iloc[0]['x_memo'], 'keep me')
        chain = self.fixtures['fixture_chain'].model_copy(deep=True)
        raw = read_shop(self.folders[chain.shop])
        raw['units.csv'].loc[2, 'Parent'] = 'bao'
        _, diagnostics = build(chain, raw)
        self.assertTrue(any('Cyclic' in w['message'] for w in diagnostics['warnings']))


if __name__ == '__main__':
    unittest.main()
