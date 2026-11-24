"""Synthetic regression checks: generic format handling and official eval wiring."""
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.inventory import read_shop, reader, build_inventory, guess_kind, compact_inventory, load_inventory
from scripts.eval import evaluate
from scripts.question_stats import cluster_question
from openpyxl import Workbook
import pandas as pd


class FoundationTests(unittest.TestCase):
    def setUp(self):
        (ROOT / 'artifacts/tests').mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'artifacts/tests')
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_csv_encoding_delimiter_text_and_preamble(self):
        (self.folder / 'source.csv').write_bytes(
            'Report;;\n;;\nIdentifier;Description;Value\n001; café ;1.234,50\n002;#N/A;NA\n'.encode('cp1252'))
        frame = read_shop(self.folder)['source.csv']
        self.assertEqual(frame.attrs['header_row'], 3)
        self.assertEqual(frame.attrs['encoding'], 'cp1258')  # ambiguous Western bytes decode losslessly
        self.assertEqual(frame.attrs['delimiter'], ';')
        self.assertEqual(frame.iloc[0].tolist(), ['001', ' café ', '1.234,50'])
        self.assertEqual(frame.iloc[1].tolist(), ['002', '#N/A', 'NA'])
        self.assertTrue(all(isinstance(v, str) for row in frame.values for v in row))
        (self.folder / 'unicode.csv').write_bytes('Identifier\tDescription\n001\tTiếng Việt\n'.encode('utf-16'))
        second = read_shop(self.folder)['unicode.csv']
        self.assertEqual(second.iloc[0, 1], 'Tiếng Việt')

    def test_all_excel_sheets_formulas_errors_and_raw_serial(self):
        book = Workbook()
        sheet = book.active
        sheet.title = 'Visible'
        sheet.append(['Report'])
        sheet.append([])
        sheet.append(['Identifier', 'Description', 'Value', 'Date'])
        sheet.append(['001', '#N/A', '=1+2', 45658])
        sheet['D4'].number_format = 'yyyy-mm-dd'
        hidden = book.create_sheet('Hidden')
        hidden.sheet_state = 'hidden'
        hidden.append(['Identifier', 'Value'])
        hidden.append(['002', '1,234.00'])
        book.create_sheet('Empty')
        book.save(self.folder / 'source.xlsx')
        frames = read_shop(self.folder)
        self.assertEqual(len(frames), 3)
        frame = frames['source.xlsx::Visible']
        self.assertEqual(frame.attrs['header_row'], 3)
        self.assertEqual(frame.iloc[0].tolist(), ['001', '#N/A', '=1+2', '45658'])
        self.assertTrue(frames['source.xlsx::Empty'].empty)
        self.assertEqual(frames['source.xlsx::Hidden'].iloc[0, 1], '1,234.00')

    def test_shared_strings_and_exact_numeric_lexeme(self):
        # Minimal XML fixture covers storage representations without type coercion.
        path = self.folder / 'shared.xlsx'
        with ZipFile(path, 'w') as z:
            z.writestr('xl/workbook.xml', f'<workbook xmlns="{reader.S[1:-1]}" xmlns:r="{reader.R[1:-1]}"><sheets><sheet name="Data" sheetId="1" r:id="r1"/></sheets></workbook>')
            z.writestr('xl/_rels/workbook.xml.rels', '<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/></Relationships>')
            z.writestr('xl/sharedStrings.xml', f'<sst xmlns="{reader.S[1:-1]}"><si><t>Identifier</t></si><si><r><t>Description</t></r></si><si><t>001</t></si></sst>')
            z.writestr('xl/worksheets/sheet1.xml', f'<worksheet xmlns="{reader.S[1:-1]}"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row><row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2"><v>1.2300</v></c></row></sheetData></worksheet>')
        self.assertEqual(read_shop(self.folder)['shared.xlsx::Data'].iloc[0].tolist(), ['001', '1.2300'])

    def test_no_confident_header_preserves_rows(self):
        (self.folder / 'source.csv').write_text('1,2\n3,4\n')
        frame = read_shop(self.folder)['source.csv']
        self.assertIsNone(frame.attrs['header_row'])
        self.assertEqual(len(frame), 2)
        self.assertTrue(frame.attrs['warnings'])

    def test_duplicate_and_blank_headers_do_not_overwrite_columns(self):
        (self.folder / 'source.csv').write_text('Name,Name,Name__2,,Value\na,b,c,d,1\n')
        frame = read_shop(self.folder)['source.csv']
        self.assertEqual(len(set(frame.columns)), 5)
        self.assertEqual(frame.iloc[0].tolist(), ['a', 'b', 'c', 'd', '1'])
        self.assertIn('duplicate header labels', frame.attrs['warnings'])
        self.assertIn('blank header cells', frame.attrs['warnings'])

    def test_sqlite_every_table_empty_schema_and_read_only(self):
        path = self.folder / 'source.sqlite'
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE "odd""table" (Identifier TEXT, Value REAL, Optional TEXT)')
            db.execute('INSERT INTO "odd""table" VALUES (?, ?, ?)', ('001', 1.5, None))
            db.execute('CREATE TABLE empty (Identifier TEXT)')
        original = path.read_bytes()
        frames = read_shop(self.folder)
        self.assertEqual(frames['source.sqlite::odd"table'].iloc[0].tolist(), ['001', '1.5', ''])
        self.assertEqual(frames['source.sqlite::empty'].columns.tolist(), ['Identifier'])
        self.assertEqual(path.read_bytes(), original)

    def test_inventory_codec_and_kind(self):
        (self.folder / 'README.md').write_text('Runtime metadata.')
        (self.folder / 'source.csv').write_text('Identifier,Description,Value\n001,Alpha,15\n002,Alpha,15\n003,,20\n')
        result = build_inventory('synthetic', self.folder)
        self.assertEqual(result['readme'], 'Runtime metadata.')
        source = result['sources'][0]
        profile = dict(zip(result['profile_fields'], result['profiles'][source['column_profiles'][1]]))
        self.assertAlmostEqual(profile['non_null_ratio'], .6667)
        self.assertEqual(result['values'][profile['top15_value_ids'][0]], 'Alpha')
        self.assertEqual(profile['top15_counts'][0], 2)
        for values, expected in [(['SP0001', 'SP0002'], 'code'), (['1.5', '2'], 'float'),
                                  (['2025-01-01', '31/01/2025'], 'date'), (['15.000đ'], 'money'), (['Thiết bị điện 220V'], 'text'), (['19tr990'], 'money')]:
            self.assertEqual(guess_kind(pd.Series(values))[0], expected)

    def test_compact_payload_round_trip(self):
        (self.folder / 'source.csv').write_text('Identifier,Description,Value\n001,Alpha,15\n')
        (self.folder / 'README.md').write_text('Complete runtime metadata. ' * 3000)
        original = build_inventory('synthetic', self.folder)
        compact = compact_inventory(original)
        self.assertEqual(compact['encoding'], 'lzma+base64-json')
        path = self.folder / 'inventory.json'
        path.write_text(json.dumps(compact))
        self.assertLess(path.stat().st_size, 30_000)
        decoded = load_inventory(path)
        self.assertEqual(decoded['readme'], original['readme'])
        self.assertEqual(decoded['sources'][0]['column_stats']['Identifier']['examples'], ['001'])
        self.assertEqual(decoded['sources'][0]['columns'], original['sources'][0]['columns'])

    def test_official_eval_wrong_missing_and_error_details(self):
        # Evaluator wiring must never require real public references.
        from scripts.common import read_jsonl
        data = self.folder / 'eval_data'
        (data / 'train').mkdir(parents=True)
        questions = {f'synthetic_{i}': dict(id=f'synthetic_{i}',business_id='synthetic',
                     question='Synthetic evaluator fixture',as_of_date='2026-01-01') for i in range(3)}
        (data / 'train/questions.jsonl').write_text(''.join(json.dumps(q)+'\n' for q in questions.values()))
        (data / 'train/answers.jsonl').write_text(''.join(json.dumps(dict(id=qid,type='number',answer=7))+'\n' for qid in questions))
        qid = next(iter(questions))
        prediction = self.folder / 'wrong.jsonl'
        prediction.write_text(json.dumps({'id': qid, 'type': 'invalid'}) + '\n')
        with contextlib.redirect_stdout(io.StringIO()):
            result = evaluate(prediction, 'train', data_root=data, destination=self.folder/'eval_output')
        self.assertEqual(result['wrong'], 1)
        self.assertEqual(result['abstain'], 2)
        self.assertAlmostEqual(result['penalized_accuracy'], -1/3, places=6)
        error = json.loads((self.folder / 'eval_output/wrong_errors.jsonl').read_text())
        self.assertEqual(error['question'], questions[qid]['question'])
        self.assertEqual(error['as_of_date'], questions[qid]['as_of_date'])
        self.assertIn('ref', error)

    def test_accent_normalization_and_intent(self):
        self.assertEqual(cluster_question('Tổng doanh thu tháng này?'), 'Revenue / sales amount')
        self.assertEqual(cluster_question('TỔNG DOANH THU THÁNG NÀY?'), cluster_question('tong doanh thu thang nay?'))
        self.assertEqual(cluster_question('Khách còn nợ bao nhiêu?'), 'Debt / repayments / receivables')


if __name__ == '__main__':
    unittest.main()
