"""Validated runtime instructions / Chỉ dẫn từ README và inventory."""
from __future__ import annotations

from typing import Literal
from datetime import date
from pydantic import BaseModel, ConfigDict, Field, model_validator
from canon.schema import TABLES, mapping_fields_for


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
    @model_validator(mode='before')
    @classmethod
    def normalize_value_maps(cls, data):
        if not isinstance(data, dict) or not isinstance(data.get('value_maps'), dict):
            return data
        maps = {}
        statuses = {'completed', 'cancelled', 'returned', 'delivering'}
        for field, mapping in data['value_maps'].items():
            if field in statuses and isinstance(mapping, list):
                maps.setdefault('status', {}).update({v: field for v in mapping if isinstance(v, str)})
                continue
            if isinstance(mapping, str) and mapping in statuses:
                maps.setdefault('status', {})[field] = mapping
                continue
            if not isinstance(mapping, dict):
                continue  # Empty lists under raw values carry no decision.
            normalized = {}
            for raw, target in mapping.items():
                if isinstance(target, str):
                    normalized[raw] = target
                elif raw in statuses and isinstance(target, list):
                    normalized.update({v: raw for v in target if isinstance(v, str)})
            maps.setdefault(field, {}).update(normalized)
        return dict(data, value_maps=maps)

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


class Grain(Contract):
    evidence: str = ""
    grain: Literal['line', 'order', 'ticket', 'ledger_event'] = 'line'
    key: list[str] = Field(default_factory=list)
    revenue: bool = False  # Explicit README designation of the revenue amount.

    @model_validator(mode='after')
    def keyed(self):
        if self.grain in ('order', 'ticket') and not self.key:
            raise ValueError('Repeated measures require their grouping key')
        return self


class RowKind(Contract):
    evidence: str = ""
    kind: Literal['goods', 'adjustment', 'fee', 'return', 'note-total-header']
    patterns: dict[str, str] = Field(min_length=1)
    inherit_key: list[str] = Field(default_factory=list)
    inherit_fields: list[str] = Field(default_factory=list)


class AliasTable(Contract):
    evidence: str = ""
    table: str
    alias_column: str
    canonical_column: str
    target_table: str
    join_column: str
    category_column: str | None = None
    target_category_column: str = 'category'


class MultiValue(Contract):
    evidence: str = ""
    separator: str = Field(min_length=1)
    meaning: str
    amount_allocation: Literal['unspecified', 'equal'] = 'unspecified'


class Composite(Contract):
    evidence: str = ""
    pattern: str
    components: list[str] = Field(min_length=1)


class AdjustmentLink(Contract):
    evidence: str = ""
    table: str
    key: list[str] = Field(min_length=1)
    amount_column: str
    target_table: str
    target_key: list[str] = Field(min_length=1)
    target_column: str
    already_net: bool
    operation: Literal['add', 'subtract'] = 'subtract'

    @model_validator(mode='after')
    def same_keys(self):
        if len(self.key) != len(self.target_key):
            raise ValueError('Adjustment keys must have equal arity')
        return self


class Conventions(Contract):
    # All references are logical table names and mapped canonical/x_* columns.
    grain: dict[str, dict[str, Grain]] = Field(default_factory=dict)
    row_kinds: dict[str, list[RowKind]] = Field(default_factory=dict)
    alias_tables: list[AliasTable] = Field(default_factory=list)
    multi_value_columns: dict[str, dict[str, MultiValue]] = Field(default_factory=dict)
    composite_columns: dict[str, dict[str, Composite]] = Field(default_factory=dict)
    adjustment_links: list[AdjustmentLink] = Field(default_factory=list)

    @model_validator(mode='before')
    @classmethod
    def null_defaults(cls, data):
        if data is None:
            return {}
        if not isinstance(data, dict): return data
        result = {k:v for k,v in data.items() if v is not None or k not in cls.model_fields}
        for name in ('grain','multi_value_columns','composite_columns'):
            if isinstance(result.get(name),dict):
                result[name] = {table:{column:value for column,value in columns.items() if value is not None}
                                if isinstance(columns,dict) else columns
                                for table,columns in result[name].items() if columns is not None}
        if isinstance(result.get('row_kinds'),dict):
            result['row_kinds'] = {table:[rule for rule in rules if rule is not None] if isinstance(rules,list) else rules
                                  for table,rules in result['row_kinds'].items() if rules is not None}
        return result


class Profile(Contract):
    shop: str
    tables: list[LogicalTable] = Field(default_factory=list)
    mappings: dict[str, Mapping] = Field(default_factory=dict)
    rules: dict[str, Rules] = Field(default_factory=dict)
    units: Units = Field(default_factory=Units)
    date_range: DateRange = Field(default_factory=DateRange)
    confidence: dict[str, float] = Field(default_factory=dict)
    repair_rounds: int = 0
    upgraded_sales: list[str] = Field(default_factory=list)
    affected_b: list[str] = Field(default_factory=list)
    affected_c: list[str] = Field(default_factory=list)
    extra_columns: dict[str, dict[str, str]] = Field(default_factory=dict)
    conventions: Conventions = Field(default_factory=Conventions)
    convention_decisions: list[dict] = Field(default_factory=list)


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


def invalid_mapping_tables(profile):
    """Select existing mappings containing targets outside their role vocabulary."""
    return {table.name for table in profile.tables
            if table.name in profile.mappings
            and any(column.field not in mapping_fields_for(table.role)
                    for columns in profile.mappings[table.name].columns.values()
                    for column in columns.values())}


def upgrade_sales(profile):
    """Idempotent migration; pending stages survive preparation and B collection."""
    has_orders = any(t.role == 'orders' for t in profile.tables)
    from canon.schema import Order
    order_fields = set(Order.model_fields) - {'order_id'}
    changed = []
    for table in profile.tables:
        if table.role == 'lines' and not has_orders:
            table.role = 'sales'
            profile.upgraded_sales.append(table.name)
            changed.append(table.name)
        if table.role not in ('lines', 'sales', 'orders'):
            continue
        mapping = profile.mappings.get(table.name)
        fields = {c.field for cols in mapping.columns.values() for c in cols.values()} if mapping else set()
        rules = profile.rules.get(table.name)
        statuses = {'completed', 'cancelled', 'returned', 'delivering'}
        status_map = rules and any(k.startswith('x_') and v and set(v.values()) <= statuses
                                  for k, v in rules.value_maps.items())
        status_extra = mapping and 'status' not in fields and (status_map or any(
            c.semantic == 'status' for cols in mapping.columns.values() for c in cols.values()))
        # Track completion independently: an intentionally absent field must not requeue forever.
        marker = 'sales_union/' + table.name
        missing_fields = 'order_id' not in fields or (table.role in ('lines', 'sales') and not fields & order_fields)
        if marker not in profile.confidence and (table.name in changed or missing_fields or status_extra):
            if table.name not in profile.affected_b:
                profile.affected_b.append(table.name)
            if table.name not in profile.affected_c:
                profile.affected_c.append(table.name)
    return changed
