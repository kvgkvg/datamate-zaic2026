"""Inclusive Gregorian periods; lunar dates come only from the supplied calendar."""
from __future__ import annotations
import calendar
import csv
from enum import Enum
from dataclasses import dataclass, replace
from datetime import date as Date, timedelta
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field, model_validator
from .errors import Unanswerable


class Comparator(str, Enum):
    gt = 'gt'
    ge = 'ge'
    lt = 'lt'
    le = 'le'
    eq = 'eq'
    ne = 'ne'

    def test(self, left, right):
        try:
            return {'gt': lambda: left > right, 'ge': lambda: left >= right,
                    'lt': lambda: left < right, 'le': lambda: left <= right,
                    'eq': lambda: left == right, 'ne': lambda: left != right}[self.value]()
        except TypeError:
            from .errors import Abstain
            raise Abstain('Kiểu dữ liệu không phù hợp phép so sánh', 'invalid_spec')


class PeriodSpec(BaseModel):
    kind: Literal['day', 'date_range', 'week', 'this_week', 'last_week', 'month',
                  'this_month', 'last_month', 'quarter', 'year', 'ytd', 'last_n_days',
                  'tet', 'before_tet', 'until_end_of_day', 'all_data', 'shift', 'weekday', 'hour']
    date: Date | None = None
    start: Date | None = None
    end: Date | None = None
    month: int | None = Field(None, ge=1, le=12)
    year: int | None = Field(None, ge=1, le=9999)
    quarter: int | None = Field(None, ge=1, le=4)
    n: int | None = Field(None, ge=1)
    lunar_year: int | None = None
    shift: Literal['morning', 'afternoon'] | None = None
    weekday: int | None = Field(None, ge=0, le=6)  # Monday=0
    hour: int | None = Field(None, ge=0, le=23)
    within: PeriodSpec | None = None

    @model_validator(mode='after')
    def validate_fields(self):
        required = {'date_range': ('start', 'end'), 'month': ('month',),
                    'quarter': ('quarter',), 'last_n_days': ('n',),
                    'shift': ('shift',), 'weekday': ('weekday',), 'hour': ('hour',)}
        for field in required.get(self.kind, ()):
            if getattr(self, field) is None:
                raise ValueError(f'{self.kind} requires {field}')
        if self.start and self.end and self.start > self.end:
            raise ValueError('start must not follow end')
        return self


@dataclass(frozen=True)
class Period:
    start: Date
    end: Date
    kind: str = 'date_range'
    weekday: int | None = None
    hours: tuple[int, int] | None = None
    lunar_year: int | None = None
    calendar_path: str | None = None

    @property
    def days(self):
        return sum(self.weekday is None or (self.start + timedelta(days=i)).weekday() == self.weekday
                   for i in range((self.end-self.start).days+1))

    def contains(self, day, hour=None):
        return (day is not None and self.start <= day <= self.end
                and (self.weekday is None or day.weekday() == self.weekday)
                and (self.hours is None or hour is not None and self.hours[0] <= hour <= self.hours[1]))

    def check_coverage(self, data_start, data_end):
        if self.end < data_start or self.start > data_end:
            raise Unanswerable('Kỳ hoàn toàn ngoài khoảng dữ liệu', 'period_outside_data')
        return self


def month_end(year, month):
    return Date(year, month, calendar.monthrange(year, month)[1])


def shift_month(day, n):
    index = day.year*12 + day.month-1+n
    y, m = divmod(index, 12)
    return Date(y, m+1, min(day.day, calendar.monthrange(y, m+1)[1]))


def tet_window(year, calendar_path=None):
    path = Path(calendar_path) if calendar_path else Path(__file__).resolve().parents[2] / 'train/calendar.csv'
    start = end = None
    if not path.is_file(): raise Unanswerable('Không có lịch âm')
    with path.open(newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if str(r.get('lunar_leap', 'false')).lower() in ('true', '1'):
                continue
            key = tuple(int(r[k]) for k in ('lunar_year', 'lunar_month', 'lunar_day'))
            if key == (year-1, 12, 23):
                start = Date.fromisoformat(r['date'])
            if key == (year, 1, 10):
                end = Date.fromisoformat(r['date'])
    if start is None or end is None:
        raise Unanswerable(f'Lịch không có cửa sổ Tết {year}')
    return start, end


def resolve(spec, as_of, data_start=None, data_end=None, calendar_path=None):
    spec = PeriodSpec.model_validate(spec) if isinstance(spec, dict) else spec
    as_of = Date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
    k = spec.kind
    d = spec.date or as_of
    y = spec.year or as_of.year
    if k in ('shift', 'weekday', 'hour'):
        base = resolve(spec.within or PeriodSpec(kind='day', date=d), as_of, data_start, data_end, calendar_path)
        return replace(base, kind=k, weekday=spec.weekday if k == 'weekday' else base.weekday,
                       hours=((6, 13) if spec.shift == 'morning' else (14, 21)) if k == 'shift'
                       else (spec.hour, spec.hour) if k == 'hour' else base.hours)
    if k == 'day': a = b = d
    elif k == 'date_range': a, b = spec.start, spec.end
    elif k in ('week', 'this_week', 'last_week'):
        a = d-timedelta(days=d.weekday())
        b = a+timedelta(days=6) if k == 'week' else d
        if k == 'last_week': a, b = a-timedelta(days=7), a-timedelta(days=1)
    elif k in ('month', 'this_month', 'last_month'):
        if k == 'month':
            m = spec.month
            if spec.year is None and Date(y, m, 1) > as_of: y -= 1
            a, b = Date(y, m, 1), month_end(y, m)
        elif k == 'this_month': a, b = as_of.replace(day=1), as_of
        else:
            a = shift_month(as_of.replace(day=1), -1)
            b = month_end(a.year, a.month)
    elif k == 'quarter':
        m = (spec.quarter-1)*3+1
        if spec.year is None and Date(y, m, 1) > as_of: y -= 1
        a, b = Date(y, m, 1), month_end(y, m+2)
    elif k in ('year', 'ytd'): a, b = Date(y, 1, 1), as_of if k == 'ytd' else Date(y, 12, 31)
    elif k == 'last_n_days': a, b = as_of-timedelta(days=spec.n-1), as_of
    elif k in ('tet', 'before_tet'):
        y = spec.lunar_year or spec.year or as_of.year
        a, b = tet_window(y, calendar_path)
        if k == 'before_tet': a, b = a-timedelta(days=(b-a).days+1), a-timedelta(days=1)
    elif k in ('all_data', 'until_end_of_day'):
        if data_start is None: raise Unanswerable('Thiếu khoảng dữ liệu')
        a, b = data_start, (data_end or as_of) if k == 'all_data' else d
    else: raise ValueError(k)
    period = Period(a, b, k, lunar_year=y if k in ('tet', 'before_tet') else None,
                    calendar_path=str(calendar_path) if calendar_path else None)
    if data_start is not None and data_end is not None: period.check_coverage(data_start, data_end)
    return period


def previous(period):
    p = period
    if p.kind == 'shift' and p.hours == (14, 21): return replace(p, hours=(6, 13))
    if p.kind == 'this_month':
        a = shift_month(p.start, -1)
        return replace(p, start=a, end=a.replace(day=min(p.end.day, month_end(a.year, a.month).day)))
    if p.kind in ('month', 'last_month', 'quarter', 'year', 'ytd'):
        months = 3 if p.kind == 'quarter' else 12 if p.kind in ('year', 'ytd') else 1
        a = shift_month(p.start, -months)
        b = shift_month(p.end, -months)
        if p.kind != 'ytd': b = month_end(b.year, b.month)
        return replace(p, start=a, end=b)
    if p.kind == 'tet':
        n = (p.end-p.start).days+1
        return replace(p, start=p.start-timedelta(days=n), end=p.start-timedelta(days=1), kind='before_tet')
    n = 7 if p.kind in ('week', 'this_week', 'last_week') else (p.end-p.start).days+1
    return replace(p, start=p.start-timedelta(days=n), end=p.end-timedelta(days=n))
