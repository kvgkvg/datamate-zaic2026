"""Deterministic profile execution / Chuẩn hóa theo profile, không đoán tên cột."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

import pandas as pd

from canon.profile import Profile, Column
from canon.schema import BOOLEANS, DATES, NUMBERS, TABLES, fields_for
from scripts.inventory import read_shop, reader


def slug(value):
    text = unicodedata.normalize('NFKD', value.replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z0-9]+', '_', text.encode('ascii', 'ignore').decode().lower()).strip('_') or 'column'


def extra_names(columns):
    """Stable collision-safe extension names, shared with the profiler."""
    names = {c: 'x_' + slug(c) for c in columns}
    for c, name in list(names.items()):
        if list(names.values()).count(name) > 1 or sum('x_' + slug(k) == name for k in columns) > 1:
            names[c] = name + '_' + hashlib.sha256(c.encode()).hexdigest()[:8]
    return names


def present(value):
    if value is None:
        return False
    if isinstance(value, (dict, list)):
        return True
    return not pd.isna(value) and str(value).strip() != ''


def sample(frame):
    """JSON-safe failing examples, including datetimes and missing cells."""
    return json.loads(frame.head(5).to_json(orient='records', date_format='iso', force_ascii=False))


def number(value, decimal='auto', quantity=False):
    if not present(value):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    text = str(value).strip().lower().replace('\u00a0', '').replace(' ', '')
    negative = text.startswith('(') and text.endswith(')')
    text = text.strip('()')
    if not quantity:
        text = re.sub(r'(?:vnđ|vnd|đ|₫)$', '', text)
        compact = re.fullmatch(r'([+-]?\d+)(?:tr|triệu)(\d{0,3})', text)
        if compact:
            whole, fraction = compact.groups()
            sign = -1 if whole.startswith('-') else 1
            return (int(whole) * 1000000 + sign * int(fraction.ljust(3, '0') or '0') * 1000) * (-1 if negative else 1)
    match = re.match(r'^[₫đ$€£]*([+-]?(?:\d[\d.,]*|[.,]\d+))(.*)$', text)
    if not match:
        return None
    raw, suffix = match.groups()
    multiplier = 1
    if not quantity:
        if suffix in ('k', 'nghìn', 'ngàn'):
            multiplier = 1000
        elif suffix in ('tr', 'triệu'):
            multiplier = 1000000
        elif suffix not in ('', 'đ', '₫', 'vnd', '$', '€', '£'):
            return None
    if multiplier > 1 and ('.' in raw or ',' in raw) and not ('.' in raw and ',' in raw):
        # A decimal coefficient precedes k/tr: 1,45tr = 1.45 million.
        raw = raw.replace(',', '.')
    elif re.fullmatch(r'[+-]?\d{1,3}([.,]\d{3})+', raw):
        raw = raw.replace(',', '').replace('.', '')
    elif decimal != 'auto':
        raw = raw.replace(',' if decimal == '.' else '.', '').replace(decimal, '.')
    elif ',' in raw and '.' in raw:
        dec = ',' if raw.rfind(',') > raw.rfind('.') else '.'
        raw = raw.replace('.' if dec == ',' else ',', '').replace(dec, '.')
    elif ',' in raw or '.' in raw:
        separator = ',' if ',' in raw else '.'
        pieces = raw.lstrip('+-').split(separator)
        if len(pieces) > 1 and all(len(p) == 3 for p in pieces[1:]):
            raw = raw.replace(separator, '')
        elif len(pieces) == 2:
            raw = raw.replace(separator, '.')
        else:
            return None
    try:
        result = float(raw) * multiplier * (-1 if negative else 1)
        return result if math.isfinite(result) else None
    except ValueError:
        return None


def parse_date(value, hint=None, year=None, month=None):
    if not present(value):
        return None
    if isinstance(value, (date, datetime, pd.Timestamp)):
        return pd.Timestamp(value)
    text = str(value).strip()
    try:
        if re.fullmatch(r'\d{5}(?:\.\d+)?', text):
            return pd.Timestamp(datetime(1899, 12, 30) + timedelta(days=float(text)))
        if re.fullmatch(r'\d{1,2}[-/]\d{1,2}', text):
            if year is None:
                return None
            day, row_month = map(int, re.split(r'[-/]', text))
            if month is not None and row_month != month:
                return None
            return pd.Timestamp(datetime(year, row_month, day))
        if hint and hint.date_format:
            try:
                return pd.Timestamp(datetime.strptime(text, hint.date_format))
            except ValueError:
                pass  # Also accept the normalized Vietnamese representation below.
        text = re.sub(r'(\d+)\s+thg\s+(\d+)\s+(\d{4})', r'\1/\2/\3', text, flags=re.I)
        # Never use today's year for incomplete dates.
        if not re.search(r'\d{4}|\d{1,2}[-/]\d{1,2}[-/]\d{2}', text):
            return None
        iso = bool(re.match(r'^\d{4}[-/]', text))
        return pd.Timestamp(pd.to_datetime(text, dayfirst=False if iso else (hint.dayfirst if hint else True), errors='raise'))
    except (ValueError, TypeError, OverflowError):
        return None


def source_period(name):
    """Use the sheet's period first, then the containing file's period."""
    year = month = None
    for part in reversed(name.split('::')):
        match = re.search(r'(?<!\d)(?:t|thang|month)?\s*(0?[1-9]|1[0-2])[-_ /](20\d{2})(?!\d)', part, re.I)
        if match:
            return int(match[2]), int(match[1])
        match = re.search(r'(?<!\d)(20\d{2})(?!\d)', part)
        if match and year is None:
            year = int(match[1])
    return year, month


def boolean(value):
    if not present(value):
        return None
    return {'true': True, 'false': False, '1': True, '0': False}.get(str(value).strip().lower())


def _source_frame(frame, source):
    if source.header_row is None or source.header_row == frame.attrs.get('header_row'):
        return frame.copy()
    if frame.attrs.get('header_origin') == 'database schema':
        raise ValueError('Header offsets do not apply to database schemas')
    # Reconstruct original raw rows using the reader's lossless preamble metadata.
    rows = frame.attrs.get('preamble', []) + [frame.attrs['original_columns']] + frame.values.tolist()
    if frame.attrs.get('header_row') is None:
        rows = frame.values.tolist()
    index = source.header_row - 1
    if index < 0 or index >= len(rows):
        raise ValueError('Invalid header_row')
    return reader._frame(rows[index + 1:], {}, rows[index])


def _mapped(profile, table, frames, metrics, money_scale=1):
    parts = []
    mapping = profile.mappings[table.name]
    all_columns = {c for columns in mapping.columns.values() for c in columns}
    extensions = extra_names(sorted(all_columns))
    descriptions = profile.extra_columns.setdefault(table.name, {})
    for source in table.sources:
        frame = _source_frame(frames[source.name], source)
        source_year, source_month = source_period(source.name)
        columns = dict(mapping.columns[source.name])
        allowed = fields_for(table.role) if table.role in TABLES else set().union(*(m.model_fields for m in TABLES.values()))
        demoted = []
        # Repair instead of failing: LLM mappings are noisy; anything not a valid, unique canonical
        # target survives as an extra column (rulebook-agnostic, no shop-specific logic).
        for column in [c for c in columns if c not in frame.columns]:
            del columns[column]; demoted.append((column, 'not in source'))
        # An empty optional barcode must not displace a populated product code.
        # Resolve only the unambiguous one-populated-column case.
        for target in {h.field for h in columns.values()} - {'extra'}:
            duplicates = [c for c,h in columns.items() if h.field == target]
            populated = [c for c in duplicates if frame[c].map(present).any()]
            if len(duplicates) > 1 and len(populated) == 1:
                for c in duplicates:
                    if c != populated[0]:
                        columns[c] = columns[c].model_copy(update={'field':'extra'})
                        demoted.append((c, target + ' (empty duplicate)'))
        seen = set()
        for column, hint in list(columns.items()):
            field = hint.field
            if field != 'extra' and (field not in allowed or field in seen):
                note = f'{field} (invalid)' if field not in allowed else f'{field} (duplicate)'
                columns[column] = hint.model_copy(update={'field': 'extra', 'description': f"{hint.description or ''} [{note}]".strip()})
                demoted.append((column, note))
            elif field != 'extra':
                seen.add(field)
        for column in frame.columns:
            if column not in columns:
                columns[column] = Column(field='extra', description='unmapped')
                demoted.append((column, 'unmapped'))
                all_columns.add(column)
        if demoted:
            metrics.append(dict(table=table.name, source=source.name, demoted_mappings=[list(d) for d in demoted]))
            extensions.update(extra_names(sorted(all_columns)))
        targets = [c.field for c in columns.values() if c.field != 'extra']
        out = pd.DataFrame(index=frame.index)
        raw_out = pd.DataFrame(index=frame.index)
        rule = profile.rules.get(table.name)
        for column, hint in columns.items():
            target = extensions[column] if hint.field == 'extra' else hint.field
            raw_out[target] = frame[column].map(lambda v: str(v) if present(v) else None)
            if hint.field == 'extra':
                descriptions[target] = hint.description
            values = frame[column].map(lambda v: str(v).strip() if present(v) else None)
            if rule:
                # Stage B may promote an extra without rerunning Stage C. Resolve
                # by the identity of this source column before its current target.
                lookup = {}
                value_map = dict(rule.value_maps.get(extensions[column], {}))
                value_map.update(rule.value_maps.get(column, {}))
                value_map.update(rule.value_maps.get(target, {}))
                for raw, mapped in value_map.items():
                    key = raw.strip()
                    if key in lookup and lookup[key] != mapped:
                        raise ValueError(f'Conflicting value mappings after whitespace normalization: {target}')
                    lookup[key] = mapped
                values = values.map(lambda v: lookup.get(v, v) if v is not None else None)
            kind = hint.kind
            if kind == 'auto':
                kind = 'number' if target in NUMBERS else 'date' if target in DATES else 'bool' if target in BOOLEANS else 'text'
            if kind in ('number', 'money', 'qty'):
                from .money import parse_money_column, MONEY
                if target in MONEY or kind == 'money':
                    parsed, convention = parse_money_column(values, hint.decimal, money_scale)
                else:
                    parsed = values.map(lambda v: number(v, hint.decimal, kind == 'qty'))
                if kind == 'qty' and 'unit' not in targets:
                    def unit(v):
                        match = re.match(r'^\s*[+-]?[\d.,]+\s*(.*)$', str(v or ''))
                        return match[1].strip() or None if match else None
                    out['unit'] = values.map(unit)
            elif kind == 'date':
                parsed = values.map(lambda v: parse_date(v, hint, source.year or source_year, source_month))
            elif kind == 'bool':
                parsed = values.map(boolean)
            else:
                parsed = values
                if target == 'aliases':
                    def aliases(value):
                        if not present(value):
                            return []
                        if hint.list_separator:
                            return [part.strip() for part in value.split(hint.list_separator) if part.strip()]
                        try:
                            decoded = json.loads(value)
                            if isinstance(decoded, list) and all(isinstance(v, str) for v in decoded):
                                return decoded
                        except (ValueError, TypeError):
                            pass
                        return [value]
                    parsed = values.map(aliases)
            nonempty = values.map(present)
            success = parsed.map(present)
            if (hint.field == 'extra' and hint.semantic == 'status' and 'status' not in targets
                    and kind not in ('number', 'money', 'qty', 'date', 'bool')):
                out['status'] = parsed
            if hint.field != 'extra':
                metrics.append(dict(table=table.name, source=source.name, column=column, field=target,
                                total=int(nonempty.sum()), parsed=int((nonempty & success).sum()),
                                examples=frame.loc[nonempty & ~success, column].head(5).tolist()))
                from .money import MONEY
                if kind in ('number', 'money', 'qty') and (target in MONEY or kind == 'money'):
                    metrics[-1].update(money_convention=convention, money_scale=money_scale)
            out[target] = parsed
            # A mapped sale date can carry an explicit clock. Date-only cells
            # must never manufacture midnight as a recorded order time.
            if target == 'order_date' and 'order_ts' not in targets:
                timed = values.map(lambda v: bool(re.search(r'[ T]\d{1,2}:\d{2}', str(v or ''))))
                out['order_ts'] = parsed.where(timed)
        if 'order_ts' in raw_out and 'order_ts' in out and 'order_date' in out:
            # A separate clock column needs its recorded sale date; never use today.
            clocks = raw_out['order_ts'].astype('string')
            timed = clocks.str.fullmatch(r'\d{1,2}:\d{2}(?::\d{2})?', na=False)
            for idx in out.index[timed & out['order_ts'].isna() & out['order_date'].notna()]:
                try:
                    clock = str(clocks.at[idx])
                    parsed_clock = datetime.strptime(clock, '%H:%M:%S' if clock.count(':') == 2 else '%H:%M').time()
                    out.at[idx,'order_ts'] = pd.Timestamp(datetime.combine(out.at[idx,'order_date'].date(), parsed_clock))
                except ValueError:
                    pass
        if table.role in ('sales', 'lines', 'orders') and 'order_id' not in out:
            # Source plus physical row position survives concat and deduplication.
            # A mapped ordinal/ticket can explicitly group repeated rows.
            ordinal = next((c for c, h in mapping.columns[source.name].items()
                            if h.field == 'line_no' and c in frame), None)
            groups = frame[ordinal] if ordinal else [None] * len(out)
            out['order_id'] = [source.name + '::' + ('ticket:' + str(v).strip() if present(v) else 'row:' + str(i))
                               for i, v in enumerate(groups, start=(source.header_row or 1) + 1)]
        if table.role in ('sales', 'lines', 'orders'):
            # Reject export furniture before fill-down can turn it into a sale.
            repeated = frame.apply(lambda row: sum(
                present(v) and slug(str(v)) == slug(str(c))
                for c, v in row.items()) >= 2, axis=1)
            blank = frame.apply(lambda row: not any(present(v) for v in row), axis=1)
            def summary(row):
                labels = list(row.values) + list(frame.loc[row.name].values)
                return (any(re.match(r'^(?:tong(?:ngay|thang|cong|ket)?|congngay|congthang|subtotal|grandtotal)(?:\d|$)',
                                     slug(str(v or '')).replace('_', '')) for v in labels)
                        and not any(present(row.get(c)) for c in ('product_id', 'qty', 'unit_price')))
            totals = out.apply(summary, axis=1)
            def annotation(row):
                cells = [(c, str(v).strip()) for c, v in row.items() if present(v)]
                return (len(cells) == 1 and bool(re.match(
                    r'^(?:ghi_chu|chu_thich|note|notes)(?:_|$)', slug(cells[0][1]))))
            annotations = frame.apply(annotation, axis=1)
            keep = ~(repeated | blank | totals | annotations)
            # Preserve totals with their explicit scope. A month footer must
            # never be interpreted as the total of its preceding sale day.
            dates = out.get('order_date', pd.Series(None,index=out.index,dtype=object)).ffill()
            if not dates.map(present).all():
                from .headers import recorded_day
                missing_dates = ~dates.map(present)
                recovered = []
                for row in out.loc[missing_dates].to_dict('records'):
                    candidates = recorded_day(row)
                    recovered.append(next(iter(candidates)) if len(candidates)==1 else None)
                dates.loc[missing_dates] = pd.to_datetime(recovered, errors='coerce')
                dates = dates.ffill()
            for idx in out.index[totals]:
                labels = [str(v) for v in out.loc[idx].values if present(v) and re.match(
                    r'^(?:tong|congngay|congthang|subtotal|grandtotal)',slug(str(v)).replace('_',''))]
                tokens = [slug(v).replace('_','') for v in labels]
                scope = ('month' if any(v.startswith(('tongthang','congthang')) for v in tokens)
                         else 'day' if any(v.startswith(('tongngay','congngay')) for v in tokens)
                         else 'source' if any(v in ('tong','tongcong','grandtotal') for v in tokens)
                         else 'unknown')
                if scope == 'unknown' and present(dates.loc[idx]):
                    stamp = parse_date(dates.loc[idx])
                    # "Total dd/mm" names a day only when its explicit day
                    # and month agree with the recorded sale date. No year
                    # is inferred from today's date or a best-fitting total.
                    if stamp is not None and any(
                            int(match[1]) == stamp.day and int(match[2]) == stamp.month
                            for label in labels for match in re.finditer(
                                r'(?<!\d)(\d{1,2})/(\d{1,2})(?!\d)',label)):
                        scope = 'day'
                for field in ('line_amount','goods_total','payable_total'):
                    if field in out and present(out.at[idx,field]):
                        metrics.append(dict(embedded_total=dict(source=source.name,field=field,
                            date=dates.loc[idx],value=out.at[idx,field],scope=scope,labels=labels)))
            if not keep.all():
                metrics.append(dict(table=table.name, source=source.name,
                                    excluded_export_rows=int((~keep).sum()),
                                    repeated_headers=int(repeated.sum()), blank_rows=int(blank.sum()),
                                    subtotal_rows=int(totals.sum()), annotation_rows=int(annotations.sum())))
            out = out.loc[keep].copy()
            raw_out = raw_out.loc[keep].copy()
        for metric in metrics:
            if metric.get('table') == table.name and metric.get('source') == source.name and 'field' in metric:
                field = metric['field']
                if field in out and field in raw_out:
                    nonempty = raw_out[field].map(present)
                    metric['retained_total'] = int(nonempty.sum())
                    metric['retained_failed'] = int((nonempty & ~out[field].map(present)).sum())
        fill_down = list(rule.fill_down) if rule else []
        if table.role in ('sales', 'lines') and 'order_id' in out and 'order_id' not in fill_down:
            fill_down.append('order_id')
        if fill_down and table.role in ('orders', 'sales', 'lines'):
            # A new nonblank order id is an absolute boundary, including reused ids later.
            if 'order_id' not in out:
                raise ValueError('fill_down requires order_id')
            boundaries = out['order_id'].map(present).cumsum()
            for column in fill_down:
                if column in out:
                    out[column] = out.groupby(boundaries, sort=False)[column].ffill()
                    if column in raw_out:
                        raw_out[column] = raw_out.groupby(boundaries, sort=False)[column].ffill()
        out['_raw_signature'] = [json.dumps({k: v for k, v in row.items() if present(v)}, ensure_ascii=False, sort_keys=True)
                                 for row in raw_out.to_dict('records')]
        out['_source'] = source.name
        parts.append(out)
    return pd.concat(parts, ignore_index=True, sort=False)


def _status_text(value):
    return slug(str(value)).replace('_', ' ') if present(value) else ''


def _status_lexicon(value):
    text = _status_text(value)
    if text in {'completed', 'cancelled', 'returned', 'delivering'}:
        return text
    for tokens, status in [
        (('huy',), 'cancelled'),
        (('tra hang', 'hoan tra', 'tra ve', 'tra lai', 'hoan hang', 'doi tra'), 'returned'),
        (('dang giao', 'van chuyen'), 'delivering'),
        (('xong', 'hoan thanh', 'da giao', 'thanh cong', 'ok'), 'completed'),
    ]:
        if any(re.search(r'\b' + re.escape(token) + r'\b', text) for token in tokens):
            return status
    return None


def _statuses(frame, rules):
    """Resolve each row in priority order; retain the deciding layer for orders."""
    statuses = {'completed', 'cancelled', 'returned', 'delivering'}
    has_status = 'status' in frame
    if not has_status:
        frame['status'] = None
    frame['status'] = frame['status'].astype(object)
    if rules:
        # Status may have been promoted from a semantic extra column, whose
        # source mapping used its x_* target rather than the canonical name.
        mapping = rules.value_maps.get('status', {})
        frame['status'] = frame['status'].map(
            lambda v: mapping.get(str(v).strip(), v) if present(v) else None).astype(object)
    layer = pd.Series(None, index=frame.index, dtype=object)
    mapped = frame['status'].isin(statuses)
    layer.loc[mapped] = 'value_map'
    note_field = rules.return_note_field if rules else 'note'
    if note_field in frame:
        note = frame[note_field]
        mapping = rules.value_maps.get(note_field, {}) if rules else {}
        detected = note.map(lambda v: mapping.get(str(v).strip()) if present(v) else None)
        mask = layer.isna() & detected.isin(statuses)
        frame.loc[mask, 'status'] = detected[mask]
        layer.loc[mask] = 'value_map'
    for field in ('status', note_field):
        if field not in frame:
            continue
        detected = frame[field].map(_status_lexicon)
        mask = layer.isna() & detected.notna()
        frame.loc[mask, 'status'] = detected[mask]
        layer.loc[mask] = 'lexicon'
    returned = pd.Series(False, index=frame.index)
    methods = rules.return_methods if rules else []
    if 'negative_qty' in methods and 'qty' in frame:
        returned |= frame['qty'].lt(0)
    if 'returned_qty_col' in methods and 'returned_qty' in frame:
        returned |= frame['returned_qty'].gt(0)
    if rules and rules.return_note_tokens and note_field in frame:
        returned |= frame[note_field].map(lambda v: any(_status_text(t) in _status_text(v) for t in rules.return_note_tokens if present(t)))
    mask = layer.isna() & returned
    frame.loc[mask, 'status'] = 'returned'
    layer.loc[mask] = 'return_detection'
    # An explicit unrecognized status remains visible. Notes without status default.
    mask = layer.isna() & (~frame['status'].map(present) if has_status else True)
    frame.loc[mask, 'status'] = rules.default_status if rules and rules.default_status else 'completed'
    layer.loc[mask] = 'default'
    frame['_status_layer'] = layer.fillna('unresolved')


def _key(value):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', str(value)).strip().casefold()) if present(value) else None


def _repair_product_key(profile, tables):
    """Choose among declared product keys using unique foreign-key coverage."""
    if 'products' not in tables or 'lines' not in tables or 'product_id' not in tables['lines']:
        return []
    products = tables['products']
    if 'product_id' not in products or not len(products): return []
    references = set(tables['lines']['product_id'].map(_key).dropna())
    if not references: return []
    candidates = set()
    for table in profile.tables:
        if table.role != 'products' or table.name not in profile.mappings: continue
        columns = profile.mappings[table.name].columns
        names = extra_names(sorted({c for cols in columns.values() for c in cols}))
        for cols in columns.values():
            keys = [c for c,h in cols.items() if h.field == 'product_id']
            if len(keys)>1: candidates.update(names[c] for c in keys)
    current = len(references & set(products['product_id'].map(_key).dropna()))
    choices = []
    for field in sorted(candidates & set(products)):
        values = products[field].map(_key)
        if values.notna().all() and values.is_unique:
            choices.append((len(references & set(values)),field))
    if not choices: return []
    best = max(score for score,_ in choices)
    winners = [field for score,field in choices if score==best]
    if best<=current or len(winners)!=1: return []
    field = winners[0]
    if 'x_original_product_id' in products: return []
    products['x_original_product_id'] = products['product_id']
    products['product_id'] = products[field]
    return [dict(source='line_product_references',field='product_id',column=field,
                 matched_before=current,matched_after=best,references=len(references))]


def _enrich(tables, role, master_role, foreign_id, foreign_name, master_id, master_name, fields):
    if role not in tables or master_role not in tables:
        return
    frame, master = tables[role], tables[master_role]
    ids, names = {}, {}
    for record in master.to_dict('records'):
        if present(record.get(master_id)):
            ids.setdefault(_key(record[master_id]), []).append(record)
        if present(record.get(master_name)):
            names.setdefault(_key(record[master_name]), []).append(record)
        for alias in record.get('aliases', []) if isinstance(record.get('aliases'), list) else []:
            names.setdefault(_key(alias), []).append(record)
    matches = []
    for record in frame.to_dict('records'):
        # Name fallback only when no code exists. Ambiguous names never guess.
        candidates = ids.get(_key(record.get(foreign_id)), []) if present(record.get(foreign_id)) else names.get(_key(record.get(foreign_name)), [])
        matches.append(candidates[0] if len(candidates) == 1 else {})
    frame['_join_' + master_role] = [bool(r) for r in matches]
    for destination, source in fields.items():
        if destination not in frame:
            frame[destination] = None
        frame[destination] = [old if present(old) else match.get(source) for old, match in zip(frame[destination], matches)]


def json_default(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if hasattr(value, 'item'):
        return value.item()
    raise TypeError(f'Cannot serialize {type(value).__name__}')


def _conversion_factors(profile, tables, warnings=None):
    warnings = warnings if warnings is not None else []
    records = [(0, c.model_dump()) for c in profile.units.conversions]
    table_name = profile.units.table
    if table_name or 'unit_conversions' in tables:
        logical = next((t for t in profile.tables if t.name == table_name or any(s.name == table_name or s.name.split('::')[0] == table_name for s in t.sources)), None)
        key = logical.role if logical and logical.role in TABLES else 'unit_conversions' if 'unit_conversions' in tables else 'other:' + table_name
        if logical and logical.role != 'unit_conversions':
            # A Stage C table reference may point to sales; these are not conversions.
            pass
        elif key not in tables:
            warnings.append(dict(kind='unit_conversion', message=f'Missing unit conversion table {table_name}'))
        else:
            rows = tables[key].to_dict('records')
            for i, row in enumerate(rows):
                # In chained layouts without an explicit parent column, the
                # multiplier refers to the next row for the same product.
                if profile.units.chained and 'parent_unit' not in tables[key]:
                    following = next((r for r in rows[i + 1:] if _key(r.get('product')) == _key(row.get('product'))), None)
                    if following:
                        row['parent_unit'] = following.get('unit')
            records += [(1, r) for r in rows]
    candidates = {}
    for priority, r in records:
        key = (_key(r.get('product')), _key(r.get('unit')))
        factor = number(r.get('source_factor', r.get('factor_to_base')))
        if None in key or factor is None or factor <= 0:
            warnings.append(dict(kind='unit_conversion', message=f'Invalid unit conversion: {key}'))
            continue
        definition = (factor, _key(r.get('parent_unit')) if profile.units.chained else None)
        candidates.setdefault(key, []).append((priority, definition))
    definitions = {}
    for key, choices in candidates.items():
        priority = max(p for p, _ in choices)
        preferred = [d for p, d in choices if p == priority]
        definitions[key] = Counter(preferred).most_common(1)[0][0]
        if len({d for _, d in choices}) > 1:
            warnings.append(dict(kind='unit_conversion', message=f'Conflicting unit conversions: {key}',
                                 chosen=definitions[key], policy='table priority, then most frequent; ties first'))
    factors = {}
    def resolve(key, trail):
        if key in factors:
            return factors[key]
        if key in trail:
            raise ValueError(f'Cyclic unit conversions: {key}')
        factor, parent = definitions[key]
        if parent:
            parent_key = (key[0], parent)
            # The final base unit is often omitted from the conversion table.
            factor *= resolve(parent_key, trail | {key}) if parent_key in definitions else 1
        factors[key] = factor
        return factor
    for key in definitions:
        try:
            resolve(key, set())
        except ValueError as exc:
            warnings.append(dict(kind='unit_conversion', message=str(exc)))
    return factors


def _order_headers(frame):
    """Stable mode on conflicts, first non-null otherwise; preserve extension values."""
    conflicts = 0
    grouped = frame.groupby('order_id', as_index=False, sort=False, dropna=False)
    result = grouped.first()
    for column in frame:
        if column == 'order_id':
            continue
        if column in TABLES['orders'].model_fields:
            def choose(values):
                nonlocal conflicts
                counts = values.dropna().value_counts(sort=False)
                if len(counts) > 1:
                    conflicts += 1
                return counts.idxmax() if len(counts) else None
            result[column] = grouped[column].agg(choose)[column]
        elif column.startswith('x_'):
            values = grouped[column].agg(lambda xs: list(dict.fromkeys(v for v in xs if present(v))))
            if any(len(v) > 1 for v in values[column]):
                result[column] = values[column]
    if 'status' in frame and '_status_layer' in frame:
        layers = frame.drop_duplicates(['order_id', 'status']).set_index(['order_id', 'status'])['_status_layer']
        result['_status_layer'] = [layers.get((r.order_id, r.status), 'unresolved') for r in result.itertuples()]
    return result, conflicts


def build(profile: Profile | dict, frames: dict[str, pd.DataFrame], *, readme=""):
    """Return tables and measured diagnostics; no source-specific heuristics."""
    if not isinstance(profile, Profile):
        profile = Profile.model_validate(profile)
    original_profile = profile
    from .repair import repair_profile
    profile, profile_repairs = repair_profile(profile, readme)
    profile.extra_columns = {}
    from .conventions import local, joins, validate_references
    validate_references(profile, profile.conventions)
    applied_conventions = []
    metrics, tables, logical_frames, warnings = [], {}, {}, []
    for table in profile.tables:
        try:
            from .money import unit_scale
            frame = _mapped(profile, table, frames, metrics, unit_scale(readme))
            frame = local(frame, table.name, profile.conventions, applied_conventions)
            if table.role in ('sales', 'lines', 'orders'):
                if 'order_id' not in frame:
                    raise ValueError(f'{table.role} requires order_id; rerun affected Stage B')
                missing = ~frame['order_id'].map(present)
                if missing.any():
                    warnings.append(dict(table=table.name, kind='missing_order_id', rows=int(missing.sum())))
                    frame = frame.loc[~missing].copy()
            rules = profile.rules.get(table.name)
            if table.role in ('sales', 'lines', 'orders'):
                from .headers import recorded_day
                def sale_day(row):
                    dates = recorded_day(row)
                    return next(iter(dates)) if len(dates) == 1 else None
                recovered = pd.Series([sale_day(row) for row in frame.to_dict('records')], index=frame.index)
                if 'order_date' in frame:
                    frame['order_date'] = frame['order_date'].where(frame['order_date'].map(present), recovered)
                else:
                    frame['order_date'] = recovered
            if table.role in ('sales', 'lines'):
                # Rulebook section 8: headers belong to the whole order, even
                # when the export repeats its id or Stage C omitted fill_down.
                headers = [c for c in TABLES['orders'].model_fields if c != 'order_id' and c in frame]
                frame[headers] = frame.groupby('order_id', sort=False)[headers].ffill()
            if table.role in ('sales', 'lines', 'orders') and rules:
                _statuses(frame, rules)
                if rules.walkin_field and rules.walkin_field in frame:
                    tokens = {_key(t) for t in rules.walkin_tokens}
                    frame['is_walkin'] = frame[rules.walkin_field].map(lambda v: _key(v) in tokens)
            if table.role in ('sales', 'lines', 'orders') and not rules:
                _statuses(frame, None)
            logical_frames[table.name] = frame
        except Exception as exc:
            warnings.append(dict(table=table.name, kind='skipped_table', message=f'{type(exc).__name__}: {exc}'))
    joins(logical_frames, profile.conventions, applied_conventions)
    for table in profile.tables:
        if table.name not in logical_frames: continue
        frame = logical_frames[table.name]
        role = 'lines' if table.role == 'sales' else table.role if table.role in TABLES else 'other:' + table.name
        tables[role] = pd.concat([tables[role], frame], ignore_index=True) if role in tables else frame
    if not any(role in tables and len(tables[role]) for role in ('orders', 'lines')):
        raise ValueError('No sales data at all: ' + json.dumps(warnings, default=json_default))
    if 'orders' in tables and not any(t.role in ('sales', 'lines') for t in profile.tables):
        # An order-only ledger records one service/ticket per row. Preserve that
        # granularity as non-goods lines, including the original work descriptions.
        tables['lines'] = tables['orders'].copy()
        tables['lines']['is_non_goods'] = True
    duplicates = 0
    if 'lines' in tables:
        lines = tables['lines']
        mask = lines[['order_id', '_raw_signature']].duplicated()
        duplicates = int(mask.sum())
        tables['lines'] = lines.loc[~mask].reset_index(drop=True)
    conflicts = 0
    if 'orders' in tables:
        # Independently mapped headers and lines can originate from the same
        # detail column. Aggregate only with raw-column identity AND arithmetic
        # evidence; ordinary repeated whole-order totals retain first-value logic.
        from .derive import repair_detail_headers
        detail_headers = repair_detail_headers(profile, tables)
        tables['orders'], count = _order_headers(tables['orders'])
        conflicts += count
    if 'lines' in tables:
        lines = tables['lines']
        fields = [c for c in lines if c in TABLES['orders'].model_fields or c.startswith(('_', 'convention_'))]
        derived, count = _order_headers(lines[fields])
        conflicts += count
        if 'orders' in tables:
            explicit = tables['orders'].set_index('order_id')
            tables['orders'] = explicit.combine_first(derived.set_index('order_id').reindex(explicit.index)).reset_index()
        else:
            tables['orders'] = derived
    from .money import repair_order_amounts
    repaired_amounts = repair_order_amounts(tables)
    from .derive import derive_line_amounts
    amount_provenance = derive_line_amounts(tables['lines'], tables['orders']) if 'lines' in tables else {}
    profile_repairs.extend(_repair_product_key(profile, tables))
    for role, id_field, name_field in [('lines', 'product_id', 'product_name')]:
        _enrich(tables, role, 'products', id_field, name_field, 'product_id', 'name',
                dict(product_id='product_id', product_name='name', base_unit='base_unit', category='category'))
    if 'lines' in tables:
        lines = tables['lines']
        matched = lines.get('_join_products', pd.Series(False, index=lines.index))
        names = lines.get('product_name', pd.Series(None, index=lines.index, dtype=object))
        service = names.map(_status_text).str.contains(
            r'\b(?:voucher|diem|phi ship|phi giao|phi phuc vu)\b', regex=True)
        negative = lines.get('line_amount', pd.Series(float('nan'), index=lines.index)).lt(0)
        flagged = lines.get('is_non_goods', pd.Series(False, index=lines.index)).eq(True)
        inferred = flagged | (~matched & (negative | service))
        lines['is_non_goods'] = inferred.where(~lines.get('_convention_row_claimed', pd.Series(False,index=lines.index)).eq(True),
            ~lines.get('row_kind', pd.Series(None,index=lines.index)).isin(['goods','return']))
    _enrich(tables, 'orders', 'customers', 'customer_id', 'customer_name', 'customer_id', 'name',
            dict(customer_id='customer_id', customer_name='name', customer_phone='phone', customer_group='group'))
    factors = _conversion_factors(profile, tables, warnings)
    conversion_records = [c.model_dump() for c in profile.units.conversions]
    conversion_records += tables.get('unit_conversions', pd.DataFrame()).to_dict('records')
    if profile.units.conversions:
        existing = tables.get('unit_conversions', pd.DataFrame())
        keys = {(_key(r.get('product')), _key(r.get('unit'))) for r in existing.to_dict('records')}
        additions = [c.model_dump() for c in profile.units.conversions
                     if (_key(c.product), _key(c.unit)) not in keys]
        if additions:
            tables['unit_conversions'] = pd.concat([existing, pd.DataFrame(additions)], ignore_index=True)
    if 'unit_conversions' in tables:
        conversions = tables['unit_conversions'].copy()
        conversions['source_factor'] = conversions['factor_to_base']
        conversions['factor_to_base'] = [factors.get((_key(r.get('product')), _key(r.get('unit'))))
                                         for r in conversions.to_dict('records')]
        tables['unit_conversions'] = conversions
    defined_units = {(_key(r.get('product')), _key(r.get('unit'))) for r in conversion_records}
    if 'lines' in tables:
        lines = tables['lines']
        def base_quantity(row):
            if present(row.get('qty_base')):
                return row['qty_base']
            qty = row.get('qty')
            if not present(qty):
                return None
            if profile.units.quantities_are_base:
                return qty
            unit = _key(row.get('unit'))
            if unit and unit == _key(row.get('base_unit')):
                return qty
            product_keys = [row.get('product_id'), row.get('product_name'), row.get('category'), '*']
            for product in product_keys:
                for candidate in [unit, re.split(r'\s+\d', unit)[0] if unit else None]:
                    factor = factors.get((_key(product), candidate))
                    if factor is not None:
                        return qty * factor
            # Section 10: units absent from conversion rows are base units.
            # Failed/cyclic definitions must not silently become factor 1.
            unresolved = any((_key(product), candidate) in defined_units for product in product_keys
                             for candidate in [unit, re.split(r'\s+\d', unit)[0] if unit else None])
            return None if unresolved else qty
        lines['qty_base'] = lines.apply(base_quantity, axis=1) if len(lines) else pd.Series(dtype=float)
        amount_provenance['qty_base_available'] = int(lines.qty_base.notna().sum())
        amount_provenance['qty_base_missing'] = int(lines.qty_base.isna().sum())
        amount_provenance['qty_base_rule'] = 'recorded; profile base quantities; matching base unit; resolved conversion; undefined units are base (rulebook section 10)'
        if 'line_no' not in lines:
            lines['line_no'] = lines.groupby('order_id', dropna=False).cumcount() + 1
        if 'orders' in tables:
            orders = tables['orders']
            lines['_join_orders'] = lines['order_id'].isin(orders['order_id'])
    # Rules execute on the logical table's canonical rows and affect matching orders.
    for table in profile.tables:
        try:
            rules = profile.rules.get(table.name)
            if rules is None:
                continue
            role = table.role if table.role in TABLES else 'other:' + table.name
            role = 'lines' if table.role == 'sales' else role
            if table.name not in logical_frames or role not in tables:
                continue
            frame = tables[role]
            source_mask = frame['_source'].isin([s.name for s in table.sources])
            if table.role == 'orders':
                if 'status' not in frame:
                    frame['status'] = None
                if rules.default_status:
                    frame.loc[source_mask, 'status'] = frame.loc[source_mask, 'status'].fillna(rules.default_status)
                if rules.walkin_field and rules.walkin_field in frame:
                    tokens = {_key(t) for t in rules.walkin_tokens}
                    frame.loc[source_mask, 'is_walkin'] = frame.loc[source_mask, rules.walkin_field].map(lambda v: _key(v) in tokens)
            returned = pd.Series(False, index=frame.index)
            if 'negative_qty' in rules.return_methods and 'qty' in frame:
                returned |= frame['qty'].lt(0)
            if 'returned_qty_col' in rules.return_methods and 'returned_qty' in frame:
                returned |= frame['returned_qty'].abs().gt(0)
            if 'note_text' in rules.return_methods and rules.return_note_field in frame:
                returned |= frame[rules.return_note_field].map(lambda v: any(_key(t) in (_key(v) or '') for t in rules.return_note_tokens))
            if 'status_value' in rules.return_methods and 'status' in frame:
                returned |= frame['status'].eq('returned')
            if 'separate_return_table' in rules.return_methods:
                returns = logical_frames.get(rules.separate_return_table)
                if returns is None:
                    warnings.append(dict(table=table.name, kind='return_rules', message='Missing separate return table'))
                    continue
                if 'order_id' in frame and 'order_id' in returns:
                    returned |= frame['order_id'].isin(returns['order_id'])
                if table.role in ('lines', 'sales') and 'qty' in returns:
                    keys = [k for k in ('order_id', 'product_id', 'product_name') if k in returns and k in frame]
                    if 'product_id' in keys and 'product_name' in keys:
                        keys.remove('product_name')
                    if len(keys) < 2:
                        warnings.append(dict(table=table.name, kind='return_rules', message='Return lines require order and product keys'))
                        continue
                    amounts = returns.groupby(keys, dropna=False)['qty'].sum().abs()
                    frame['returned_qty'] = [max(abs(r['returned_qty']) if present(r.get('returned_qty')) else 0,
                                                 amounts.get(tuple(r[k] for k in keys), 0)) for r in frame.to_dict('records')]
            if 'separate_return_table' not in rules.return_methods and '_status_layer' in frame:
                # Negative quantities are physical return evidence even when
                # an inherited header says the original sale was completed.
                negative = frame['qty'].lt(0) if 'negative_qty' in rules.return_methods and 'qty' in frame else False
                returned &= frame['_status_layer'].isin(['default', 'unresolved', 'return_detection']) | negative
            returned &= source_mask
            if 'orders' in tables and 'order_id' in frame:
                orders = tables['orders']
                if 'status' not in orders:
                    orders['status'] = None
                mask = orders['order_id'].isin(frame.loc[returned, 'order_id'])
                changed = mask & ~orders['status'].eq('returned')
                orders.loc[mask, 'status'] = 'returned'
                orders.loc[changed, '_status_layer'] = 'return_detection'
        except Exception as exc:
            warnings.append(dict(table=table.name, kind='skipped_rules', message=f'{type(exc).__name__}: {exc}'))
    for role, frame in tables.items():
        if role == 'orders' and 'source' not in frame:
            frame['source'] = frame['_source']
        if role == 'lines':
            extras = [c for c in frame if c.startswith('x_')]
            frame['extra'] = [{c: r[c] for c in extras if present(r[c])} for r in frame.to_dict('records')]
        # Builder-only join flags and source lineage stay in diagnostics, not user tables.
    convention_roles = {t.name:('lines' if t.role=='sales' else t.role if t.role in TABLES else 'other:'+t.name)
                        for t in profile.tables}
    for convention in applied_conventions:
        convention['role'] = convention_roles[convention['table']]
    diagnostics = dict(conventions=applied_conventions, profile_repairs=profile_repairs, derivations=amount_provenance if 'lines' in tables else {},
                       repaired_detail_headers=detail_headers if 'orders' in tables and 'detail_headers' in locals() else 0,
                       embedded_totals=[m['embedded_total'] for m in metrics if 'embedded_total' in m],
                       status_layers=tables['orders']['_status_layer'].value_counts().to_dict() if 'orders' in tables else {},
                       warnings=warnings, parse=metrics, repaired_order_amount_lines=repaired_amounts, duplicate_lines_removed=duplicates, order_conflicts=conflicts,
                       join_coverage={f'{role}->{c[6:]}': dict(total=len(frame), matched=int(frame[c].sum()),
                                      examples=sample(frame.loc[~frame[c], [k for k in frame if not k.startswith('_')]]))
                                      for role, frame in tables.items() for c in frame if c.startswith('_join_')})
    from .attributes import enrich_products
    catalogues = {role: frame.where(frame.notna(), None).to_dict('records')
                  for role, frame in tables.items() if role == 'products' or role.startswith('other:')}
    products = enrich_products(catalogues)
    if products: tables['products'] = pd.DataFrame(products)
    clean = {role: frame.drop(columns=[c for c in frame if c.startswith('_')]) for role, frame in tables.items()}
    original_profile.extra_columns = profile.extra_columns
    return clean, diagnostics


def coerce_schema(frame, role):
    """Give Arrow one schema type per column, including all-null columns."""
    stored = frame.copy()
    fields = fields_for(role)
    for column in stored:
        values = stored[column]
        if column in fields and column in NUMBERS:
            parsed = values.map(number)
            if column == 'line_no':
                parsed = parsed.map(lambda v: int(v) if present(v) and math.isfinite(v) and v == int(v) else None)
            stored[column] = pd.array(parsed, dtype='Int64' if column == 'line_no' else 'Float64')
        elif column in fields and column in DATES:
            stored[column] = pd.to_datetime(values.map(parse_date), errors='coerce')
        elif column in fields and column in BOOLEANS:
            stored[column] = pd.array(values.map(boolean), dtype='boolean')
        elif column in fields and column in ('extra', 'aliases'):
            continue  # Serialized as JSON with round-trip metadata below.
        else:
            stored[column] = values.map(lambda v: json.dumps(v, ensure_ascii=False, default=json_default) if isinstance(v, (dict, list)) else str(v) if present(v) else None).astype('string')
    return stored


def save_tables(tables, diagnostics, profile, destination):
    """Publish manifest last; remove stale optional tables by manifest ownership."""
    folder = Path(destination)
    folder.mkdir(parents=True, exist_ok=True)
    try:
        import pyarrow  # noqa: F401
        extension = 'parquet'
    except ImportError:
        extension = 'pkl'
    manifest = dict(tables={}, capabilities={role: role in tables for role in TABLES},
                    other_tables={}, json_columns={}, diagnostics=diagnostics)
    manifest['convention_table_roles'] = {t.name:('lines' if t.role=='sales' else t.role if t.role in TABLES else 'other:'+t.name)
                                          for t in profile.tables}
    for role, frame in tables.items():
        filename = ('other_' + slug(role[6:]) + '_' + hashlib.sha256(role.encode()).hexdigest()[:8] if role.startswith('other:') else role) + '.' + extension
        path = folder / filename
        if extension == 'parquet':
            stored = coerce_schema(frame, role)
            for column in stored:
                if any(isinstance(value, (dict, list)) for value in frame[column]):
                    stored[column] = frame[column].map(lambda v: json.dumps(v if present(v) else None, ensure_ascii=False, default=json_default)).astype('string')
                    manifest['json_columns'].setdefault(role, []).append(column)
            stored.to_parquet(path, index=False)
        else:
            frame.to_pickle(path)
        manifest['tables'][role] = filename
        if role.startswith('other:'):
            manifest['other_tables'][role] = profile.extra_columns.get(role[6:], {})
    old = folder / 'manifest.json'
    if old.exists():
        for filename in json.loads(old.read_text())['tables'].values():
            if filename not in manifest['tables'].values():
                (folder / Path(filename).name).unlink(missing_ok=True)
    old.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, default=json_default) + '\n')
    return manifest


def build_shop(profile, shop_folder, destination):
    errors = []
    readme = '\n'.join(p.read_text(encoding='utf-8-sig') for p in Path(shop_folder).iterdir() if p.name.casefold() == 'readme.md')
    tables, diagnostics = build(profile, read_shop(shop_folder, errors=errors), readme=readme)
    diagnostics['warnings'].extend(errors)
    save_tables(tables, diagnostics, profile, destination)
    return tables, diagnostics


def load_tables(destination):
    folder = Path(destination)
    manifest = json.loads((folder / 'manifest.json').read_text())
    tables = {role: pd.read_parquet(folder / name) if name.endswith('.parquet') else pd.read_pickle(folder / name)
              for role, name in manifest['tables'].items()}
    for role, columns in manifest.get('json_columns', {}).items():
        for column in columns:
            tables[role][column] = tables[role][column].map(json.loads)
    return tables, manifest['diagnostics']
