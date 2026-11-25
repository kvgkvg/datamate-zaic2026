"""Validated query plans, conservative entity resolution, and JSON-safe answers."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Literal
from functools import lru_cache
from pydantic import BaseModel, Field, ConfigDict, model_validator
from rapidfuzz.fuzz import WRatio, token_set_ratio
import unicodedata
import re
from .core import identity, day
from .errors import Unanswerable, Abstain, Ambiguous
from .period import PeriodSpec, Comparator, resolve, previous
from .measures import REGISTRY, evaluate, rounded, divide, select, stock_rows, lot_rows, debt_rows


class Filter(BaseModel):
    dim: str
    op: Literal['eq','ne','gt','ge','lt','le','in','not_in','contains'] = 'eq'
    value: Any = None
    values: list[Any] | None = None


class Rank(BaseModel):
    order: Literal['desc','asc'] = 'desc'
    k: int | None = Field(None,ge=1)
    by: str | None = None


class Threshold(BaseModel):
    comparator: Comparator
    value: float


class Output(BaseModel):
    type: Literal['number','percent','date','date_month','string','list','table','boolean'] = 'number'
    columns: list[str] = Field(default_factory=list)


class EntityMention(BaseModel):
    dim: str
    text: str


class CompareTo(BaseModel):
    model_config = ConfigDict(extra='forbid')
    kind: Literal['previous', 'same_period_last_year', 'before_tet', 'morning', 'price_increase']
    n: int | None = Field(None, ge=1)
    new_price: float | None = None

    @model_validator(mode='after')
    def validate_window(self):
        if self.kind == 'price_increase' and self.n is None:
            raise ValueError('price_increase requires n')
        return self


class ValueOutput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    measure: str
    period: PeriodSpec | None = None
    filters: list[Filter] = Field(default_factory=list)


class Series(BaseModel):
    model_config = ConfigDict(extra='forbid')
    measure: str
    unit: Literal['month', 'week', 'day']
    count: int = Field(ge=1, le=366)
    end: date
    order: Literal['asc', 'desc'] = 'asc'


class Reduction(BaseModel):
    model_config = ConfigDict(extra='forbid')
    op: Literal['count', 'any', 'percent', 'increasing', 'decreasing']
    distinct_by: str | None = Field(None, min_length=1)


class QuerySpec(BaseModel):
    model_config = ConfigDict(extra='forbid')
    measure: str
    period: PeriodSpec
    compare_period: PeriodSpec | None = None
    compare_to: CompareTo | None = None
    compare_op: Literal['diff','pct_change','ratio','share_of_total'] | None = None
    filters: list[Filter] = Field(default_factory=list)
    group_by: list[str] = Field(default_factory=list)
    rank: Rank | None = None
    threshold: Threshold | None = None
    output: Output = Field(default_factory=Output)
    outputs: list[ValueOutput] | None = Field(None, min_length=1, max_length=366)
    series: Series | None = None
    reduction: Reduction | None = None
    entities: list[EntityMention] = Field(default_factory=list)
    params: dict[str,Any] = Field(default_factory=dict)

    @model_validator(mode='after')
    def validate_reduction(self):
        r = self.reduction
        if r is None: return self
        if self.outputs is not None and self.series is not None:
            raise ValueError('Choose outputs or series')
        expected = {'count':'number', 'any':'boolean', 'percent':'percent',
                    'increasing':'boolean', 'decreasing':'boolean'}[r.op]
        if self.output.type != expected:
            raise ValueError('Reduction output must be '+expected)
        if self.rank or self.compare_op or self.compare_to or self.compare_period:
            raise ValueError('Reduction cannot combine with ranking or comparison')
        sequence = self.outputs is not None or self.series is not None
        if r.op in ('increasing', 'decreasing'):
            if not sequence or self.group_by or self.threshold or r.distinct_by:
                raise ValueError('Monotonicity requires only an ordered scalar sequence')
            if self.series and self.series.order != 'asc':
                raise ValueError('Monotonicity series must be chronological')
        elif sequence:
            raise ValueError('Count/any/percent require groups or a collection measure')
        elif r.op == 'percent' and (not self.group_by or not self.threshold):
            raise ValueError('Percent reduction requires groups and an aggregate threshold')
        elif not self.group_by:
            m = REGISTRY.get(self.measure)
            if not m or m.default_aggregation != 'list' or m.output_kind != 'name':
                raise ValueError('Reduction requires a collection-valued measure')
        if self.group_by:
            m = REGISTRY.get(self.measure)
            if not m or m.output_kind not in ('money', 'count', 'qty', 'percent') or m.default_aggregation == 'list':
                raise ValueError('Group reduction requires a scalar numeric measure')
        if r.distinct_by and (self.group_by or r.op not in ('count', 'any')):
            raise ValueError('distinct_by is only for collection count/any')
        return self


@dataclass
class Result:
    value: Any
    type: str
    evidence: dict = field(default_factory=dict)

    def to_dict(self):
        return {'type': 'date' if self.type == 'date_month' else self.type, 'answer': self.value}


@dataclass(frozen=True)
class Candidate:
    code: str
    name: str
    score: float


def folded(text):
    text = str(text).replace('đ','d').replace('Đ','D')
    return identity(''.join(c for c in unicodedata.normalize('NFD',text) if not unicodedata.combining(c)))


@lru_cache(maxsize=32768)
def entity_tokens(text):
    text = str(text).replace('đ', 'd').replace('Đ', 'D')
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if not unicodedata.combining(c)).casefold()
    # Unit suffixes remain tokens: 500mg == 500 mg, sizes/numbers are never dropped.
    return re.findall(r'[a-z]+|\d+', text)


@lru_cache(maxsize=32768)
def entity_score(text, alias):
    needle, target = folded(text), folded(alias)
    if needle == target: return 100.0
    left, right = entity_tokens(text), entity_tokens(alias)
    a, b = set(left), set(right)
    score = WRatio(needle, target)
    if a and b:
        # Only complete tokens establish containment; "An" is not in "Loan".
        if a <= b or b <= a:
            score = max(score, 94.0)
        else:
            score = max(score, min(94.0, token_set_ratio(' '.join(left), ' '.join(right))))
        # Initialisms such as H10V vs hộp 10 vỉ retain every numeric component.
        compact = ''.join(t if t.isdigit() else t[0] for t in right)
        reverse = ''.join(t if t.isdigit() else t[0] for t in left)
        if (len(right) >= 3 and needle == compact) or (len(left) >= 3 and target == reverse):
            score = max(score, 94.0)
    # A conflicting recorded strength/size cannot be repaired by fuzzy spelling.
    numbers_a = {t for t in left if t.isdigit()}
    numbers_b = {t for t in right if t.isdigit()}
    if numbers_a and numbers_b and not (numbers_a <= numbers_b or numbers_b <= numbers_a):
        score = min(score, 79.0)
    return score


class EntityResolver:
    def __init__(self, shop): self.shop=shop

    def candidates(self, dim, text):
        s=self.shop; choices={}
        def add(code,name,aliases=()):
            if code is not None:
                name = name or code
                choices.setdefault(str(code),(str(name),set()))[1].update([str(code),str(name),*aliases])
        if dim in ('product','product_id','product_name'):
            for key,r in s.products.items():
                add(key,r.get('name'),[*(r.get('aliases') or []), *(r.get('convention_aliases_name') or []),
                    *(r.get('convention_aliases_product_id') or [])])
        elif dim in ('category','active_ingredient','ingredient','brand'):
            col='active_ingredient' if dim=='ingredient' else dim
            for r in s.products.values(): add(r.get(col),r.get(col))
        elif dim in ('customer','customer_id'):
            for r in s.tables.get('customers',[]): add(r.get('customer_id'),r.get('name'))
            for r in s.tables.get('orders',[]): add(s.customer_key(r),r.get('customer_name'))
        elif dim in ('staff','staff_id'):
            for r in s.tables.get('orders',[]):
                add(r.get('staff_id') or r.get('staff_name'),r.get('staff_name'),
                    r.get('convention_aliases_staff_name') or r.get('convention_aliases_staff_id') or [])
        elif dim=='supplier':
            for r in s.tables.get('purchases',[]): add(r.get('supplier'),r.get('supplier'))
        else:
            raise Abstain(f'Chiều không hỗ trợ phân giải: {dim}', 'unsupported_dimension')
        return sorted([Candidate(k,name,max(entity_score(text,a) for a in aliases))
                       for k,(name,aliases) in choices.items()],key=lambda c:(-c.score,c.code))

    def resolve(self,dim,text,min_score=80,margin=8):
        candidates=self.candidates(dim,text)
        # An actual catalogue code takes precedence over all name matches.
        exact_codes = [c for c in candidates if folded(c.code) == folded(text)]
        if dim in ('product', 'product_id', 'product_name'):
            exact_codes = [c for c in exact_codes if self.shop.products.get(c.code, {}).get('product_id')]
        if len(exact_codes) == 1: return exact_codes[0]
        exact_names = [c for c in candidates if c.score == 100]
        if len(exact_names) == 1: return exact_names[0]
        if len(exact_names) > 1:
            raise Ambiguous('Tên thực thể không duy nhất', exact_names[:5])
        if not candidates or candidates[0].score<min_score: raise Ambiguous('Không tìm thấy thực thể chắc chắn',candidates[:5])
        if len(candidates)>1 and candidates[0].score-candidates[1].score<margin:
            raise Ambiguous('Tên thực thể không duy nhất',candidates[:5])
        return candidates[0]

    def resolve_filter(self, dim, text):
        from nlu.entities import ALIASES
        if not isinstance(text, str): raise Abstain('Giá trị thực thể phải là chuỗi', 'invalid_spec')
        dim = ALIASES.get(dim, dim)
        if dim == 'product':
            codes = [c for c in self.candidates(dim, text)
                     if folded(c.code) == folded(text) and self.shop.products.get(c.code, {}).get('product_id')]
            if len(codes) == 1: return dim, codes[0]
            categories = [c for c in self.candidates('category', text)
                          if folded(c.code) == folded(text)]
            if len(categories) == 1: return 'category', categories[0]
            # Explicit category/group syntax is resolved against a recorded
            # dimension. Keep a category filter rather than selecting one item.
            category_text = re.sub(r'^(?:nh[oó]m(?:\s+h[aà]ng)?|lo[aạ]i|category|group)\s+', '', text.strip(), flags=re.I)
            if category_text != text.strip():
                categories = [c for c in self.candidates('category',category_text) if c.score==100]
                if len(categories)==1: return 'category', categories[0]
                if len(categories)>1: raise Ambiguous('Tên thực thể không duy nhất',categories[:5])
            products = self.candidates('product', text)
            if products and products[0].score == 100:
                return dim, self.resolve(dim, text)
            needle = folded(text)
            supersets = [c for c in products
                         if needle and set(entity_tokens(text)) < set(entity_tokens(c.name))]
            if len(supersets) > 1:
                raise Ambiguous('Tên thực thể không duy nhất', supersets[:5])
        return dim, self.resolve(dim, text)


def format_value(value, output_type, kind='qty'):
    if isinstance(value,(date,datetime)):
        return value.strftime('%Y-%m' if output_type=='date_month' else '%Y-%m-%d')
    if isinstance(value,dict): return {k:format_value(v,output_type,kind) for k,v in value.items()}
    if isinstance(value,(list,tuple)): return [format_value(v,output_type,kind) for v in value]
    if isinstance(value,bool) or value is None or isinstance(value,str): return value
    if isinstance(value,(int,float)):
        return rounded(value,0 if kind in ('money','count') else 2)
    raise Unanswerable(f'Giá trị không định dạng được: {type(value).__name__}')


def table_to_list(value, columns=()):
    """Project an existing table column in row order, without synthesizing values."""
    if not isinstance(value, dict) or set(value) != {'columns', 'rows'}:
        return value
    available, rows = value['columns'], value['rows']
    if not isinstance(available,list) or not all(isinstance(c,str) for c in available) or not isinstance(rows,list):
        raise Abstain('Invalid table shape')
    if not available or len(set(available)) != len(available):
        raise Abstain('Invalid table columns')
    if len(columns) > 1: raise Abstain('List projection requires one column')
    column = columns[0] if columns else available[0]
    if column not in available: raise Abstain('Unknown list projection column')
    i = available.index(column)
    if any(not isinstance(row, list) or len(row) != len(available) for row in rows):
        raise Abstain('Invalid table rows')
    return [row[i] for row in rows]


def reduce_collection(value, reduction):
    if not isinstance(value, list): raise Abstain('Reduction requires collection rows')
    if reduction.distinct_by:
        field = reduction.distinct_by
        if any(not isinstance(r, dict) or r.get(field) is None for r in value):
            raise Abstain('Missing distinct_by field')
        try: value = {r[field] for r in value}
        except TypeError: raise Abstain('distinct_by requires scalar keys')
    return bool(value) if reduction.op == 'any' else len(value)


def _label(shop,dim,key):
    if dim in ('product','product_id','product_name'): return shop.product(key).get('name') or key
    if dim in ('customer','customer_id'):
        for r in shop.tables.get('orders',[]):
            if shop.customer_key(r)==key: return r.get('customer_name') or key
    if dim in ('staff','staff_id'):
        for r in shop.tables.get('orders',[]):
            if (r.get('staff_id') or r.get('staff_name'))==key: return r.get('staff_name') or key
    return key


def _group_source(shop,period,spec):
    if spec.measure == 'service_count':
        from .conventions import explode
        return explode(shop.lines(period),spec.params.get('field'))
    if spec.measure.startswith(('purchase','supplier','avg_purchase')):
        return [r for r in shop.dated('purchases','date',period) if r.get('status')!='cancelled']
    if spec.measure=='other_tables':
        if spec.params.get('date_field','date') is None:
            if period.kind != 'all_data': raise Unanswerable('Bảng không ngày không hỗ trợ lọc kỳ')
            rows = shop.require(spec.params['table'])
        else: rows = shop.dated(spec.params['table'],spec.params.get('date_field','date'),period)
        from .conventions import explode
        field = spec.params.get('field')
        return explode(rows,field) if field and spec.params.get('aggregation') == 'count' else rows
    if spec.measure.startswith(('stock','out_of_stock')): return stock_rows(shop,period)
    if spec.measure.startswith(('expiring','nearest_expiry')): return lot_rows(shop,period,n=spec.params.get('n'))
    if spec.measure=='new_members': return shop.dated('customers','registered_date',period)
    if spec.measure=='delivery_batches': return shop.dated('deliveries','delivery_date',period)
    if spec.measure in ('debt_outstanding_at','debt_age'): return debt_rows(shop,period)
    if spec.measure in ('order_count','cancelled_order_count','returned_order_count','cancel_rate','distinct_customers','new_customers','orders_per_customer'):
        order_rows=shop.all_orders(period)
        if all(any(dim in r for r in order_rows) for dim in spec.group_by): return order_rows
    # Joined lines expose both order and product dimensions, including zero-quantity services.
    return shop.lines(shop.history(period.end) if spec.measure.startswith('debt_') else period,
                      all_status=spec.measure in ('cancelled_order_count','returned_order_count','cancel_rate','most_cancelling_customer','hardest_working_staff'))


def execute(shop, spec, *, calendar_path=None):
    """Return a Result or a typed failure; entity resolver itself raises Ambiguous."""
    try:
        repairs = []
        if isinstance(spec, QuerySpec) and (spec.outputs is not None or spec.series is not None):
            spec = spec.model_dump(mode='json')
        if isinstance(spec, dict):
            from .repair import repair_spec
            spec, repairs = repair_spec(spec)
            q = QuerySpec.model_validate(spec)
        else: q = spec
        if q.compare_to and q.compare_op not in ('diff','pct_change','ratio'):
            raise Abstain('compare_to requires a comparison operation', 'invalid_spec')
        if q.outputs is not None or q.series is not None:
            if q.outputs is not None and q.series is not None:
                raise Abstain('Choose outputs or series', 'invalid_spec')
            if q.compare_op or q.group_by or q.rank or q.threshold or q.compare_to:
                raise Abstain('Multi-value plans require scalar children', 'invalid_spec')
            outputs = q.outputs
            if q.series:
                from datetime import timedelta
                from .period import shift_month, month_end
                series = q.series
                outputs = []
                for i in range(series.count-1, -1, -1):
                    if series.unit == 'month':
                        d = shift_month(series.end.replace(day=1), -i)
                        period = PeriodSpec(kind='month', month=d.month, year=d.year)
                    elif series.unit == 'week':
                        d = series.end-timedelta(days=series.end.weekday()+7*i)
                        period = PeriodSpec(kind='week', date=d)
                    else:
                        period = PeriodSpec(kind='day', date=series.end-timedelta(days=i))
                    outputs.append(ValueOutput(measure=series.measure, period=period))
                if series.order == 'desc': outputs.reverse()
            children = []
            for output in outputs:
                child = q.model_copy(deep=True)
                child.outputs = child.series = None
                child.reduction = None
                child.measure = output.measure
                child.period = output.period or q.period
                child.filters += output.filters
                child.output = Output(type='number')
                result = execute(shop, child, calendar_path=calendar_path)
                if not isinstance(result, Result): return result
                children.append(result)
            values = [r.value for r in children]
            if q.reduction:
                if len(values) < 2: raise Abstain('Monotonicity requires at least two values')
                values = all(b > a if q.reduction.op == 'increasing' else b < a
                             for a,b in zip(values, values[1:]))
            return Result(values, q.output.type if q.reduction else 'list', {
                'repairs': repairs,
                'convention_dependency': any(r.evidence.get('convention_dependency') for r in children),
                'conventions': [c for r in children for c in r.evidence.get('conventions',[])],
                'entities': [e for r in children for e in r.evidence.get('entities', [])],
                'derived_dependency': any(r.evidence.get('derived_dependency') for r in children),
                'outputs': [r.evidence for r in children]})
        from nlu.entities import screen_entities, ALIASES, ENTITY_DIMS
        q = q.model_copy(deep=True)
        dropped = screen_entities(q, shop.as_of)
        from .capabilities import unrecorded_concept
        needed = [f.dim for f in q.filters]+q.group_by+[e.dim for e in q.entities]
        if isinstance(q.params.get('capability_concept'),str): needed.append(q.params['capability_concept'])
        probe = q.params.get('capability_measure') if q.measure == 'unanswerable' else q.measure
        if probe in REGISTRY: needed += list(REGISTRY[probe].required_capabilities)
        absent = unrecorded_concept(shop, needed)
        if absent: return Unanswerable('Khái niệm không được ghi: '+absent, 'info_not_recorded')
        if q.measure == 'unanswerable':
            # The model's reason is not evidence. Only an explicit supported
            # capability probe can independently establish missing data.
            probe = q.params.get('capability_measure')
            if probe in REGISTRY:
                from .capabilities import missing_capabilities
                missing = missing_capabilities(shop, probe)
                if missing: return Abstain('Thiếu khả năng chưa chứng minh thiếu nguồn: '+', '.join(missing), 'engine_gap')
            return Abstain('LLM unanswerable chưa được kiểm chứng', 'unverified_unanswerable')
        if q.measure not in REGISTRY: raise Abstain(f'Số đo chưa định nghĩa: {q.measure}', 'unsupported_measure')
        if q.output.type == 'percent' and not q.compare_op and not q.reduction and REGISTRY[q.measure].output_kind != 'percent':
            raise Abstain('Phần trăm thiếu phép so sánh hoặc tỉ trọng')
        p=resolve(q.period,shop.as_of,shop.data_start,shop.data_end,calendar_path)
        filters=list(q.filters); resolved=[]
        params = dict(q.params)
        mentions = list(q.entities)
        # Explicit entity arguments are filters, regardless of where a small
        # model put them. Never evaluate free-form SQL or Python parameters.
        for source, dim in {'product':'product', 'product_id':'product', 'product_name':'product',
                            'customer':'customer', 'customer_id':'customer', 'customer_name':'customer',
                            'category':'category', 'staff':'staff_id', 'staff_id':'staff_id',
                            'supplier':'supplier'}.items():
            value = params.pop(source, None)
            if value is not None:
                if not isinstance(value, str): raise Abstain('Tham số thực thể không phải chuỗi')
                if not any(e.dim == dim and e.text == value for e in mentions):
                    mentions.append(EntityMention(dim=dim, text=value))
        unsupported_params = {'shop', 'period', 'filters', 'query', 'sql', 'filter',
                              'tables', 'aggregations', 'aggregate', 'sum', 'order_by',
                              'sort', 'output_columns', 'group_by', 'min_orders',
                              'total_customers', 'entities', 'within', 'group',
                              'compare_to', 'compare_period', 'compare_op',
                              'unit_conversions', 'stock', 'channels', 'calculation',
                              'period_before', 'period_after', 'date_range_after'}
        if params.keys() & unsupported_params or (q.measure != 'other_tables' and isinstance(params.get('table'), dict)):
            raise Abstain('Tham số không phải QuerySpec có cấu trúc')
        if q.measure == 'most_popular_item' and q.output.type == 'list' and not q.group_by:
            params['k'] = q.rank.k if q.rank and q.rank.k else len(shop.products)
        resolver = EntityResolver(shop)
        # Canonicalize existing filters first: they must be valid before they
        # can cover an unresolved redundant model mention.
        for f in filters:
            dim = ALIASES.get(f.dim, f.dim)
            if dim not in ENTITY_DIMS: continue
            def canonical(value):
                if not isinstance(value,str): raise Abstain('Giá trị thực thể phải là chuỗi', 'invalid_spec')
                candidate = resolver.resolve(dim, value)
                resolved.append(candidate.__dict__)
                return candidate.code
            if f.op == 'eq':
                f.dim, candidate = resolver.resolve_filter(dim, f.value)
                f.value = candidate.code
                resolved.append(candidate.__dict__)
            elif f.op == 'ne': f.value = canonical(f.value)
            elif f.op in ('in','not_in'):
                f.values = [canonical(v) for v in (f.values if f.values is not None else f.value)]
        from nlu.entities import drop_reason
        for mention in mentions:
            reason = drop_reason(mention.dim, mention.text, shop.as_of)
            if reason:
                dropped[reason] = dropped.get(reason, 0) + 1
                continue
            dim = ALIASES.get(mention.dim, mention.dim)
            try:
                dim, candidate = resolver.resolve_filter(dim, mention.text)
            except Ambiguous:
                if not any(ALIASES.get(f.dim, f.dim) == dim for f in filters): raise
                dropped['covered_unresolved'] = dropped.get('covered_unresolved', 0) + 1
                continue
            filters.append(Filter(dim=dim,value=candidate.code))
            resolved.append(candidate.__dict__)
        cp = None
        if q.compare_op and q.compare_op != 'share_of_total':
            from .comparison import windows
            p, cp, filters = windows(shop, q, p, filters, calendar_path)
        kind=REGISTRY[q.measure].output_kind
        collection_measure = REGISTRY[q.measure].default_aggregation == 'list' and kind == 'name'
        grouped_cache = {}
        if q.group_by and not q.compare_op and not collection_measure:
            from .vector import fast, UNSUPPORTED
            names = {q.measure, *(q.output.columns[len(q.group_by):] if q.output.type == 'table' else [])}
            if q.rank and q.rank.by and q.rank.by != 'code': names.add(q.rank.by)
            for name in names:
                values = fast(name,shop,p,filters,group_by=q.group_by,**params)
                if values is not UNSUPPORTED: grouped_cache[name] = values
        def compute(ff,name=None):
            name=name or q.measure
            if name in grouped_cache and len(ff) == len(filters)+len(q.group_by):
                return grouped_cache[name].get(tuple(f.value for f in ff[len(filters):]), 0)
            a=evaluate(name,shop,p,ff,**params)
            if not q.compare_op: return a
            if q.compare_op=='share_of_total': return 100*divide(a,evaluate(name,shop,p,(),**params))
            b=evaluate(name,shop,cp,ff,**params)
            if q.compare_op=='diff': return a-b
            if q.compare_op=='pct_change': return 100*divide(a-b,b)
            return divide(a,b)
        value_kind='percent' if q.compare_op in ('pct_change','share_of_total') else 'qty' if q.compare_op=='ratio' else kind
        if q.group_by:
            if q.measure in grouped_cache:
                rows = [dict(zip(q.group_by,g)) for g in grouped_cache[q.measure]]
            else:
                rows=select(_group_source(shop,p,q),filters)
            if any(dim in ('product','product_id','product_name') for dim in q.group_by): rows=[r for r in rows if r.get('is_goods',True)]
            if rows and any(all(dim not in r for r in rows) for dim in q.group_by): raise Unanswerable('Thiếu chiều nhóm')
            groups={tuple(r.get(dim) for dim in q.group_by) for r in rows}
            groups={g for g in groups if all(v is not None for v in g)}
            entries=[]
            for g in groups:
                ff=filters+[Filter(dim=d,value=v) for d,v in zip(q.group_by,g)]
                value=compute(ff)
                if collection_measure:
                    if not value: continue
                    value = sum(r.get('qty_remaining',r.get('qty_base',0)) for r in value)
                if q.threshold and not q.threshold.comparator.test(value,q.threshold.value): continue
                score=tuple(str(v) for v in g) if q.rank and q.rank.by == 'code' else compute(ff,q.rank.by) if q.rank and q.rank.by else value
                if collection_measure and not (q.rank and q.rank.by):
                    members=compute(ff)
                    score=min(day(r['expiry']) for r in members) if members and members[0].get('expiry') else tuple(str(v) for v in g)
                entries.append((g,value,score,ff))
            entries.sort(key=lambda e:tuple(str(v) for v in e[0]))
            entries.sort(key=lambda e:e[2],reverse=False if q.rank and q.rank.by == 'code' else (not q.rank or q.rank.order=='desc') if not collection_measure or q.rank and q.rank.by else False)
            population = len(groups)
            if q.rank and q.rank.k: entries=entries[:q.rank.k]
            labels=lambda e:[_label(shop,d,v) for d,v in zip(q.group_by,e[0])]
            if q.reduction:
                value = (100*divide(len(entries), population) if q.reduction.op == 'percent' else
                         bool(entries) if q.reduction.op == 'any' else len(entries))
                value = format_value(value, q.output.type, 'percent' if q.reduction.op == 'percent' else 'count')
            elif q.output.type=='table':
                cols=q.output.columns or q.group_by+[q.measure]
                measures=cols[len(q.group_by):]
                table=[]
                for e in entries:
                    table.append(labels(e)+[format_value(e[1] if col==q.measure else compute(e[3],col),q.output.type,
                                                       value_kind if col==q.measure else REGISTRY[col].output_kind) for col in measures])
                value={'columns':cols,'rows':table}
            elif q.output.type=='list': value=[labels(e)[0] if len(q.group_by)==1 else labels(e) for e in entries]
            elif q.output.type=='string':
                if not entries: raise Unanswerable('Không có đối tượng phù hợp')
                value=labels(entries[0])[0]
            elif q.output.type in ('date','date_month'):
                if not entries or len(q.group_by) != 1: raise Abstain('Cần một chiều ngày')
                value = format_value(day(labels(entries[0])[0]), q.output.type)
            elif q.output.type=='boolean': value=bool(entries)
            else:
                if len(entries)!=1: raise Abstain('Cần kiểu danh sách hoặc bảng cho nhiều nhóm')
                value=format_value(labels(entries[0])[0] if q.group_by == ['hour'] else entries[0][1],q.output.type,value_kind)
        else:
            value=compute(filters)
            if q.threshold:
                if isinstance(value,list):
                    value=[r for r in value if q.threshold.comparator.test(r.get(q.measure,r.get('qty_base')),q.threshold.value)]
                else: value=q.threshold.comparator.test(value,q.threshold.value)
            if q.reduction:
                value = reduce_collection(value, q.reduction)
                value_kind = 'count'
            if isinstance(value,list) and value and isinstance(value[0],dict):
                value.sort(key=lambda r:str(r.get('product') or r.get('lot_id') or r.get('name')))
                if any(r.get('expiry') for r in value): value.sort(key=lambda r:day(r['expiry']))
                if kind == 'name' and q.output.type != 'table' and q.measure != 'nearest_expiry_lot':
                    distinct = {}
                    for row in value:
                        key = row.get('product') or row.get('product_id') or row.get('lot_id') or row.get('name')
                        distinct.setdefault(key, row)
                    value = list(distinct.values())
                if q.rank and q.rank.k: value=value[:q.rank.k]
                if q.output.type=='table':
                    cols=q.output.columns or ['name','qty_base']
                    value={'columns':cols,'rows':[[r.get(c) if c!='name' else r.get('name') or shop.product(r.get('product')).get('name') for c in cols] for r in value]}
                else:
                    names=[r.get('name') or shop.product(r.get('product')).get('name') or r.get('lot_id') for r in value]
                    value=list(dict.fromkeys(names))
            if q.measure=='nearest_expiry_lot' and isinstance(value,dict):
                value=value['expiry'] if q.output.type in ('date','date_month') else value.get('lot_id')
            if kind=='name' and isinstance(value,(str,list)):
                dim={'loyal_customer':'customer','big_spender':'customer','most_cancelling_customer':'customer','most_popular_item':'product','hardest_working_staff':'staff','staff_best_seller':'staff'}.get(q.measure)
                if dim: value=[_label(shop,dim,v) for v in value] if isinstance(value,list) else _label(shop,dim,value)
            if q.output.type in ('date','date_month') and isinstance(value,str): value=day(value)
            if q.output.type == 'string' and isinstance(value, list) and len(value) == 1:
                value = value[0]
            value=format_value(value,q.output.type,value_kind)
        if q.output.type == 'list': value = table_to_list(value, q.output.columns)
        if q.output.type=='boolean' and not isinstance(value,bool): raise Abstain('Cần ngưỡng hoặc điều kiện boolean')
        if q.output.type=='string' and not isinstance(value,str): raise Abstain('Kết quả không phải một tên')
        if q.output.type in ('number','percent') and (isinstance(value,bool) or not isinstance(value,(int,float))):
            raise Abstain('Kết quả không phải một số')
        if q.output.type=='list' and not isinstance(value,list): raise Abstain('Kết quả không phải danh sách')
        from .comparison import derived_dependency
        from .conventions import provenance
        conventions = provenance(shop,q)
        return Result(value,q.output.type,{'repairs':repairs, 'derived_dependency':derived_dependency(shop,q), 'compare_period': {'start':cp.start.isoformat(),'end':cp.end.isoformat()} if cp else None, 'measure':q.measure,'period':{'start':p.start.isoformat(),'end':p.end.isoformat()},
                                           'convention_dependency':bool(conventions), 'conventions':conventions,
                                           'entity_mentions_dropped':dropped,'as_of':shop.as_of.isoformat(),'entities':resolved,'filters':[f.model_dump() for f in filters],
                                           'derivations':shop.metadata.get('derivations',{})})
    except (Unanswerable,Abstain) as error: return error


class Executor:
    def __init__(self,shop): self.shop=shop
    def execute(self,spec,**kwargs): return execute(self.shop,spec,**kwargs)
