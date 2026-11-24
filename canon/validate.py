"""Execution checks with counts, ratios, examples / Kiểm tra và báo cáo số liệu."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from canon.builder import parse_date, present, sample, json_default
from canon.schema import DATES


def validate(profile, tables, diagnostics):
    checks = []
    def add(name, matched, total, *, table=None, threshold=1, strict=False, examples=None, blocking=False):
        ratio = matched / total if total else None
        checks.append(dict(name=name, table=table, matched=int(matched), total=int(total), ratio=ratio,
                           threshold=threshold, strict=strict, blocking=blocking, applicable=bool(total),
                           passed=bool(ratio > threshold if strict else ratio >= threshold) if ratio is not None else True,
                           examples=examples or []))
    for role in ('orders', 'lines'):
        add('required_table', int(role in tables and len(tables[role]) > 0), 1, table=role, blocking=True)
    for metric in diagnostics['parse']:
        if 'column' not in metric or metric.get('field', '').startswith('x_') or metric.get('field') == 'extra':
            continue
        critical_date = metric.get('field') == 'order_date'
        add('parse:' + metric['source'] + '/' + metric['column'], metric['parsed'], metric['total'],
            table=metric['table'], threshold=.95 if critical_date else .98, strict=not critical_date,
            blocking=critical_date, examples=metric['examples'])
    orders, lines = tables.get('orders'), tables.get('lines')
    if orders is not None:
        status = orders.get('status', pd.Series(None, index=orders.index, dtype=object))
        ok = status.isin(['completed', 'cancelled', 'returned', 'delivering'])
        add('status_coverage', ok.sum(), len(orders), table='orders', threshold=.95, blocking=True, examples=sample(orders.loc[~ok]))
        ids = orders.get('order_id', pd.Series(None, index=orders.index, dtype=object)).map(present).astype(bool)
        add('order_id_present', ids.sum(), len(orders), table='orders')
    add('order_header_conflicts', int(diagnostics.get('order_conflicts', 0) == 0), 1, table='orders',
        examples=[{'conflicting_fields': diagnostics.get('order_conflicts', 0)}])
    if lines is not None:
        if {'line_amount', 'qty', 'unit_price'} <= set(lines):
            discount = lines['line_discount'].fillna(0) if 'line_discount' in lines else 0
            ok = (lines['line_amount'] - (lines['qty'] * lines['unit_price'] - discount)).abs().le(1)
            add('line_amount_arithmetic', ok.sum(), len(lines), table='lines', threshold=.95, examples=sample(lines.loc[~ok]))
        else:
            add('line_amount_arithmetic', 0, 0, table='lines')
        available = lines.get('qty_base', pd.Series(None, index=lines.index, dtype=object)).map(present)
        goods = ~lines['is_non_goods'].eq(True) if 'is_non_goods' in lines else pd.Series(True, index=lines.index)
        add('qty_base_availability', (available & goods).sum(), goods.sum(), table='lines', threshold=.9,
            blocking=bool(profile.units.conversions or profile.units.table or profile.units.quantities_are_base
                          or 'unit_conversions' in tables),
            examples=sample(lines.loc[goods & ~available]))
        if orders is not None and 'order_id' in lines and 'order_id' in orders:
            ok = lines['order_id'].isin(orders['order_id']) & lines['order_id'].map(present).astype(bool)
            add('join:lines->orders', ok.sum(), len(lines), table='lines', examples=sample(lines.loc[~ok]))
            if 'goods_total' in orders and 'line_amount' in lines:
                sums = lines.loc[goods].groupby('order_id')['line_amount'].sum(min_count=1)
                compared = orders.loc[orders['goods_total'].notna()]
                ok = (compared['goods_total'] - compared['order_id'].map(sums)).abs().le(1)
                add('goods_total_vs_lines', ok.sum(), len(compared), table='orders', examples=sample(compared.loc[~ok]))
            else:
                add('goods_total_vs_lines', 0, 0, table='orders')
        coverage = diagnostics.get('join_coverage', {}).get('lines->products')
        if coverage:
            add('join:lines->products', coverage['matched'], coverage['total'], table='lines', examples=coverage.get('examples'))
        else:
            add('join:lines->products', 0, 0, table='lines')
    first, last = parse_date(profile.date_range.first), parse_date(profile.date_range.last)
    for role, frame in tables.items():
        for column in set(frame) & DATES:
            # Due dates, expiry and birthdays are not dates of dataset events.
            if column in ('due_date', 'expiry', 'birthday'):
                continue
            dates = pd.to_datetime(frame[column], errors='coerce')
            if first is None and last is None:
                add('date_range:' + column, 0, 0, table=role)
                continue
            ok = dates.notna()
            if first is not None:
                ok &= dates.ge(first)
            if last is not None:
                ok &= dates.lt(last.normalize() + pd.Timedelta(days=1))
            add('date_range:' + column, ok.sum(), dates.notna().sum(), table=role,
                examples=sample(frame.loc[dates.notna() & ~ok]))
    return dict(shop=profile.shop, passed=all(c['passed'] or not c['blocking'] for c in checks),
                convention_decisions=profile.convention_decisions,
                warnings=diagnostics.get('warnings', []) + [dict(kind='validation', check=c['name'], ratio=c['ratio'])
                    for c in checks if not c['passed'] and not c['blocking']], repair_rounds=profile.repair_rounds, duplicate_lines_removed=diagnostics['duplicate_lines_removed'], checks=checks)


def write_report(report, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f'# Canonical validation: {report["shop"]}', '',
             f'Passed: {report["passed"]}. Repair rounds: {report["repair_rounds"]}. '
             f'Exact duplicate lines removed: {report["duplicate_lines_removed"]}.', '',
             'N/A means the check is not applicable and passes. Only blocking checks affect validation.', '',
             '| Check | Table | Matched / total | Ratio | Requirement | Result |',
             '|---|---|---:|---:|---|---|']
    for check in report['checks']:
        ratio = f'{check["ratio"]:.4f}' if check['ratio'] is not None else 'N/A'
        result = 'N/A' if not check.get('applicable', check['total']) else 'PASS' if check['passed'] else 'FAIL' if check.get('blocking', True) else 'WARN'
        name = check['name'].replace('|', '\\|')
        lines.append(f'| {name} | {check["table"] or ""} | {check["matched"]} / {check["total"]} | {ratio} | '
                     f'{">" if check["strict"] else ">="} {check["threshold"]} | {result} |')
        if check['passed'] is False and check['examples']:
            lines += ['', '```json', json.dumps(check['examples'], ensure_ascii=False, default=json_default, indent=2), '```', '']
    if report.get('convention_decisions'):
        lines += ['', '## Convention gate decisions', '']
        for decision in report['convention_decisions']:
            lines.append(f"- {decision['section']}: {'ACCEPT' if decision['accepted'] else 'REJECT'} — {decision['reason']}")
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    path.with_suffix('.json').write_text(json.dumps(report, ensure_ascii=False, default=json_default, indent=2) + '\n', encoding='utf-8')
