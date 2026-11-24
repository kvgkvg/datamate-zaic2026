"""Read raw tabular cells without business rules or type coercion.

CSV text is decoded strictly; empty cells remain empty strings (including literal
NA/null/error text). XLSX uses the stored XML values, so numeric/date serials,
formulas, whitespace and error strings survive without Excel display formatting.
SQLite is opened read-only; NULL becomes ''. Header decisions live in df.attrs.
"""
from __future__ import annotations

import codecs
import csv
from itertools import islice
from collections import Counter
from io import StringIO
from pathlib import Path
import posixpath
import re
import sqlite3
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pandas as pd

TABULAR_SUFFIXES = {'.csv', '.xlsx', '.sqlite', '.sqlite3', '.db'}
S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
NUMBER = re.compile(r'^[+\-]?[\d\s.,]+(?:[%₫đ]|vnd)?$', re.I)
DATE = re.compile(r'^\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?(?:[ T].*)?$')
CODE = re.compile(r'^[A-Za-z]{1,8}[-_]?\d{3,}$')


def decode_text(raw: bytes) -> tuple[str, str]:
    if raw.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        return raw.decode('utf-32'), 'utf-32'
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return raw.decode('utf-16'), 'utf-16'
    encodings = ['utf-8-sig'] if raw.startswith(codecs.BOM_UTF8) else ['utf-8']
    encodings += ['cp1258', 'cp1252', 'latin-1']
    for encoding in encodings:
        try:
            return raw.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError('No supported text encoding')


def _is_label(value: str) -> bool:
    value = value.strip()
    return (any(c.isalpha() for c in value) and not NUMBER.fullmatch(value)
            and not DATE.fullmatch(value) and not CODE.fullmatch(value))


def detect_header(rows: list[list[str]], scan_rows: int = 50):
    """First dense, mostly nonnumeric label row, relative to content columns.

    Sparse metadata/title rows cannot qualify just because Excel formatted many
    unused columns. If no candidate qualifies, preserve all rows and flag review.
    """
    sample = rows[:scan_rows]
    active = {i for row in sample for i, value in enumerate(row) if value.strip()}
    if not active:
        return None, {'warnings': ['empty source'], 'header_row': None}
    for index, row in enumerate(sample):
        values = [row[i] for i in sorted(active) if i < len(row) and row[i].strip()]
        density = len(values) / len(active)
        labels = sum(_is_label(v) for v in values) / max(1, len(values))
        if density >= .7 and labels >= .6:
            warnings = []
            if density < 1:
                warnings.append('blank header cells')
            if len(set(values)) != len(values):
                warnings.append('duplicate header labels')
            return index, {'header_row': index + 1, 'density': round(density, 3),
                           'label_ratio': round(labels, 3), 'warnings': warnings}
    return None, {'header_row': None, 'warnings': ['no confident header; all rows retained']}


def _frame(rows, metadata, columns=None):
    rows = [[str(v) if v is not None else '' for v in row] for row in rows]
    # Ignore trailing empty formatting, never internal blank cells or rows.
    while rows and not any(v != '' for v in rows[-1]):
        rows.pop()
    width = max([len(columns or [])] + [max((i + 1 for i, v in enumerate(r) if v != ''), default=0)
                                           for r in rows])
    if columns is None:
        header, info = detect_header(rows)
        metadata.update(info)
        originals = rows[header][:width] if header is not None else []
        metadata['preamble'] = rows[:header] if header is not None else []
        if header is not None:
            rows = rows[header + 1:]
    else:
        originals = list(columns)
        metadata.update(header_row=None, warnings=[], header_origin='database schema')
    originals += [''] * (width - len(originals))
    names, used = [], set()
    for i, value in enumerate(originals):
        base = value if value.strip() else f'__column_{i + 1}'
        name, suffix = base, 2
        while name in used:
            name = f'{base}__{suffix}'
            suffix += 1
        used.add(name)
        names.append(name)
    metadata['original_columns'] = originals
    frame = pd.DataFrame([r[:width] + [''] * max(0, width - len(r)) for r in rows],
                         columns=names, dtype=object)
    frame.attrs.update(metadata)
    return frame


def _csv(path, max_rows=None):
    text, encoding = decode_text(path.read_bytes())
    # Try complete records, allowing quoted delimiters and title/preamble rows.
    candidates = []
    for delimiter in (',', ';', '\t', '|'):
        preview = []
        for row in csv.reader(StringIO(text), delimiter=delimiter):
            preview.append(row)
            if len(preview) == 50:
                break
        widths = Counter(len(r) for r in preview if len(r) > 1)
        score = max((count * (width - 1) for width, count in widths.items()), default=0)
        candidates.append((score, delimiter))
    delimiter = max(candidates, key=lambda item: item[0])[1]
    return _frame(list(islice(csv.reader(StringIO(text), delimiter=delimiter), max_rows)),
                  {'format': 'csv', 'encoding': encoding, 'delimiter': delimiter})


def _column_index(reference):
    n = 0
    for char in re.match(r'[A-Za-z]+', reference)[0].upper():
        n = n * 26 + ord(char) - ord('A') + 1
    return n - 1


def _rich_text(element):
    # Concatenate rich-text runs but not phonetic annotations.
    return ''.join(t.text or '' for t in element.findall(f'{S}t') +
                   element.findall(f'{S}r/{S}t'))


def _xlsx(path, max_rows=None):
    with ZipFile(path) as archive:
        shared = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            with archive.open('xl/sharedStrings.xml') as stream:
                for _, element in ET.iterparse(stream, events=('end',)):
                    if element.tag == S + 'si':
                        shared.append(_rich_text(element))
                        element.clear()
        relations = {e.attrib['Id']: e.attrib['Target'] for e in
                     ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        for sheet in workbook.findall(f'{S}sheets/{S}sheet'):
            target = relations[sheet.attrib[R + 'id']]
            member = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
            # Chartsheets are not tabular worksheets.
            if '/chartsheets/' in member:
                continue
            rows, prior = [], 0
            with archive.open(member) as stream:
                for _, element in ET.iterparse(stream, events=('end',)):
                    if element.tag != S + 'row':
                        continue
                    row_number = int(element.get('r', prior + 1))
                    if max_rows is not None and row_number > max_rows: break
                    rows.extend([[] for _ in range(max(0, row_number - prior - 1))])
                    row = []
                    for cell in element.findall(S + 'c'):
                        index = _column_index(cell.get('r')) if cell.get('r') else len(row)
                        row.extend([''] * max(0, index + 1 - len(row)))
                        kind = cell.get('t')
                        value = cell.findtext(S + 'v', '')
                        formula = cell.find(S + 'f')
                        if formula is not None:
                            value = '=' + (formula.text or '')
                        elif kind == 's':
                            value = shared[int(value)] if value else ''
                        elif kind == 'inlineStr':
                            inline = cell.find(S + 'is')
                            value = _rich_text(inline) if inline is not None else ''
                        row[index] = value
                    rows.append(row)
                    prior = row_number
                    element.clear()
            yield sheet.attrib['name'], _frame(rows, {'format': 'xlsx', 'cell_values': 'stored XML text'})


def _sqlite(path, max_rows=None):
    # mode=ro prevents creating or changing source files.
    connection = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        for (table,) in tables.fetchall():
            quoted = '"' + table.replace('"', '""') + '"'
            cursor = connection.execute(f'SELECT * FROM {quoted}')
            columns = [description[0] for description in cursor.description]
            yield table, _frame(cursor.fetchall() if max_rows is None else cursor.fetchmany(max_rows), {'format': 'sqlite'}, columns)
    finally:
        connection.close()


def read_shop(shop_folder: str | Path, *, errors=None, max_rows=None) -> dict[str, pd.DataFrame]:
    """Load every CSV, XLSX sheet, and SQLite table recursively; fail loudly.

    Keys are relative filenames, with ::sheet/table for containers. Only shop
    source files are accessed. Metadata includes 1-based header_row and warnings.
    """
    folder = Path(shop_folder)
    if max_rows is not None and max_rows < 1: raise ValueError('max_rows must be positive')
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    sources = {}
    for path in sorted(folder.rglob('*')):
        if not path.is_file() or path.suffix.lower() not in TABULAR_SUFFIXES:
            continue
        name = path.relative_to(folder).as_posix()
        try:
            if path.suffix.lower() == '.csv':
                sources[name] = _csv(path, max_rows)
            else:
                loader = _xlsx if path.suffix.lower() == '.xlsx' else _sqlite
                for member, frame in loader(path, max_rows):
                    sources[f'{name}::{member}'] = frame
        except Exception as exc:
            if errors is not None:
                errors.append(dict(kind='skipped_source', source=name, message=f'{type(exc).__name__}: {exc}'))
                continue
            raise RuntimeError(f'{folder.name}/{name}: {exc}') from exc
    return sources
