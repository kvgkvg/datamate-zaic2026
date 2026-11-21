"""Validated runtime instructions / Chỉ dẫn từ README và inventory."""
from __future__ import annotations

from typing import Literal
from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator
from canon.schema import TABLES


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Source(Contract):
    name: str
    header_row: int | None = Field(default=None, ge=1)  # None uses raw_reader detection
    year: int | None = Field(default=None, ge=1, le=9999)


class LogicalTable(Contract):
    name: str
    role: str = Field(pattern='^(?:' + '|'.join(TABLES) + '|other:.+)$')
    sources: list[Source]
    description: str = ''

    @model_validator(mode='after')
    def role_known(self):
        if self.role not in TABLES and not self.role.startswith('other:'):
            raise ValueError(f'Unknown table role {self.role}')
        if not self.sources:
            raise ValueError('Logical tables require sources')
        return self


class Column(Contract):
    field: str  # canonical field or extra
    description: str
    kind: Literal['auto', 'text', 'number', 'money', 'date', 'qty', 'bool'] = 'auto'
    date_format: str | None = None
    dayfirst: bool = True
    decimal: Literal['auto', '.', ','] = 'auto'
    semantic: Literal['', 'status', 'note', 'payment', 'channel', 'walkin'] = ''
    list_separator: str | None = None


class Mapping(Contract):
    # Source -> source column -> instruction. Every source column must be present.
    columns: dict[str, dict[str, Column]]


class Rules(Contract):
    value_maps: dict[str, dict[str, str]] = Field(default_factory=dict)
    fill_down: list[str] = Field(default_factory=list)
    default_status: Literal['completed', 'cancelled', 'returned', 'delivering'] | None = None
    walkin_field: str | None = None
    walkin_tokens: list[str] = Field(default_factory=list)
    return_methods: list[Literal['status_value', 'negative_qty', 'returned_qty_col',
                                 'note_text', 'separate_return_table']] = Field(default_factory=list)
    return_note_field: str = 'note'
    return_note_tokens: list[str] = Field(default_factory=list)
    separate_return_table: str | None = None


class Conversion(Contract):
    product: str
    unit: str
    factor_to_base: float
    parent_unit: str | None = None


class Units(Contract):
    conversions: list[Conversion] = Field(default_factory=list)
    table: str | None = None
    chained: bool = False
    # Explicit README permission when all sold quantities already use base units.
    quantities_are_base: bool = False


class DateRange(Contract):
    first: str | None = None
    last: str | None = None

    @model_validator(mode='after')
    def valid_dates(self):
        for value in (self.first, self.last):
            if value and date.fromisoformat(value).isoformat() != value:
                raise ValueError('Date boundaries must be ISO YYYY-MM-DD')
        if self.first and self.last and self.first > self.last:
            raise ValueError('Date range is reversed')
        return self


class Profile(Contract):
    shop: str
    tables: list[LogicalTable] = Field(default_factory=list)
    mappings: dict[str, Mapping] = Field(default_factory=dict)
    rules: dict[str, Rules] = Field(default_factory=dict)
    units: Units = Field(default_factory=Units)
    date_range: DateRange = Field(default_factory=DateRange)
    confidence: dict[str, float] = Field(default_factory=dict)
    repair_rounds: int = 0
    extra_columns: dict[str, dict[str, str]] = Field(default_factory=dict)


class Roles(Contract):
    tables: list[LogicalTable]


class Values(Contract):
    rules: dict[str, Rules]


class Repair(Contract):
    # A single repair patches these profile slices; role/source selection stays fixed.
    mappings: dict[str, Mapping]
    rules: dict[str, Rules]
    units: Units
    date_range: DateRange
