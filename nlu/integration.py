"""Question-only corrections shared by live execution and stored-spec replay."""
import re
import json
from types import SimpleNamespace
from rapidfuzz.fuzz import partial_ratio, ratio
from engine.query import Filter, QuerySpec
from engine.period import PeriodSpec
from engine.repair import repair_spec, sample_json
from engine.errors import Ambiguous
from .normalize import normalize, fold
from .temporal import tag


def parse_question_sample(row, question):
    """Apply temporal evidence before final validation, including missing months.

    Only temporal/output fields are adapted here. The complete QuerySpec is
    validated normally afterwards; unrelated invalid model fields still fail.
    """
    raw = sample_json(row)
    cleaned, repairs = repair_spec(raw)
    repairs += phrase_repairs(cleaned, question['question'])
    cleaned, more_repairs = repair_spec(cleaned)
    repairs += more_repairs
    # Reuse the temporal comparison-family cues; a structured baseline alone
    # is insufficient evidence that the question asks for a comparison.
    plain = fold(normalize(question['question']))
    cue = comparison_cue(plain)
    if cleaned.get('compare_to') and not cleaned.get('compare_op') and cue:
        op = {'percent':'pct_change', 'number':'diff'}.get((cleaned.get('output') or {}).get('type'))
        if op:
            cleaned['compare_op'] = op
            repairs.append('spec.compare_op:comparison_family_'+op)
    def period(value):
        try: return PeriodSpec.model_validate(value) if value is not None else None
        except ValueError: return value
    output = dict(cleaned.get('output') or {})
    adapter = SimpleNamespace(period=period(cleaned.get('period')),
                              compare_period=period(cleaned.get('compare_period')),
                              compare_op=cleaned.get('compare_op'),
                              output=SimpleNamespace(type=output.get('type','number')))
    changes = temporal_overrides(adapter,question)
    # Explicit comparison-family wording owns the structured comparator, just
    # as temporal evidence owns the main period. Otherwise a stale generated
    # compare_to silently overrides a correctly tagged last-month baseline.
    family = explicit_comparison_family(question['question'], adapter.compare_op)
    if family:
        if (cleaned.get('compare_to') or {}).get('kind') != family:
            cleaned['compare_to'] = {'kind': family}
            changes.append('compare_to:explicit_' + family)
    for field in ('period','compare_period'):
        value = getattr(adapter,field)
        if isinstance(value,PeriodSpec): value = value.model_dump(mode='json',exclude_none=True)
        cleaned[field] = value
    if cleaned.get('compare_to') is not None:
        # Structured baseline owns comparison resolution; temporal tagging must
        # not manufacture a second, conflicting baseline.
        cleaned['compare_period'] = None
    if (cleaned.get('outputs') is not None or cleaned.get('series') is not None) and cleaned.get('reduction') is None:
        cleaned['group_by'] = []
        cleaned['rank'] = None
    cleaned['compare_op'] = adapter.compare_op
    output['type'] = adapter.output.type
    cleaned['output'] = output
    return QuerySpec.model_validate(cleaned), repairs, changes


def explicit_comparison_family(question, compare_op):
    """Resolve only one unambiguous, explicit same-period family."""
    families = set(re.findall(r'\bcung ky (thang|nam) truoc\b', fold(normalize(question))))
    if len(families) == 1 and compare_op in ('diff', 'pct_change', 'ratio'):
        return 'previous' if 'thang' in families else 'same_period_last_year'
    return None


def phrase_repairs(spec, question):
    """Rulebook wording only; no shop IDs, answers, or example entities."""
    text = fold(normalize(question)); changes = []
    # Remove the payment use of "trả" before looking for independent returns.
    payment = r'\b(?:tra|thanh toan)\s+(?:bang|qua)\b'
    if re.search(payment, text) and not re.search(r'\b(?:tra|hoan|returned|return)\b', re.sub(payment, '', text)):
        filters = spec.get('filters', [])
        spec['filters'] = [f for f in filters if not (f.get('dim') == 'status'
                            and f.get('op', 'eq') == 'eq' and f.get('value') == 'returned')]
        if len(spec['filters']) != len(filters): changes.append('phrase:payment_not_returned')
    output = spec.setdefault('output', {'type':'number'})
    if re.search(r'trung binh (?:moi|mot) don|gia tri trung binh (?:cua )?(?:mot|moi) don', text):
        spec.update(measure='avg_order_value', compare_op=None, compare_period=None)
        output['type'] = 'number'; changes.append('phrase:avg_order_value')
    if re.search(r'(?:chiem|dong gop).*?(?:%|phan tram)', text) and re.search(r'doanh thu|dthu|revenue',text):
        if re.search(r'nhom khach',text): spec['measure'] = 'customer_group_share'
        elif re.search(r'nhom|loai|mat hang|san pham|hang|thuoc',text):
            spec.update(measure='revenue', compare_op='share_of_total', compare_period=None)
        output['type'] = 'percent'; changes.append('phrase:revenue_share')
    dims = [('ngay','day','date'),('thang','month','date_month'),('tuan','week','date'),
            ('gio','hour','number'),('mat hang|san pham|mon','product','string'),
            ('khach(?: hang)?','customer','string'),('nhan vien','staff_id','string'),
            ('nha cung cap','supplier','string')]
    extrema = re.search(r'\b(?:cao|nhieu|lon|thap|it|nho|som|muon) nhat\b',text)
    if extrema:
        for pattern,dim,type_ in dims:
            if re.search(r'\b(?:'+pattern+r') nao\b',text):
                spec['group_by'] = [dim]
                spec['rank'] = dict(order='asc' if re.search(r'thap|it|nho|som',extrema[0]) else 'desc', k=1)
                output['type'] = type_; changes.append('phrase:extreme_'+dim); break
    top = re.search(r'\btop\s+(\d+)\b',text) or re.search(r'\b(\d+)\s+(?:mat hang|san pham|mon|khach(?: hang)?|nhan vien|nha cung cap)\b.*?nhieu nhat',text)
    if top:
        for pattern,dim,_ in reversed(dims[4:]):
            if re.search(r'\b(?:'+pattern+r')\b',text): spec['group_by'] = [dim]; break
        spec['rank'] = dict(order='desc',k=int(top[1]))
        output['type'] = 'table' if re.search(r'kem|cung|bao gom|va.*(?:doanh thu|so luong)',text) else 'list'
        changes.append('phrase:top_k')
    if output.get('type') in ('date','date_month') and not spec.get('group_by'):
        # Measures that already return a date retain their own semantics.
        from engine.measures import REGISTRY
        measure = REGISTRY.get(spec.get('measure'))
        if measure and measure.output_kind != 'date':
            spec['group_by'] = ['month' if output['type']=='date_month' else 'day']
            spec['rank'] = dict(order='desc', k=1)
            changes.append('phrase:date_rank')
    # A ranked named measure becomes its underlying reduction for grouping.
    if spec.get('group_by'):
        spec['measure'] = {'busiest_day':'revenue','most_popular_item':'qty_sold_base',
                           'staff_best_seller':'revenue','big_spender':'revenue',
                           'loyal_customer':'order_count'}.get(spec.get('measure'),spec.get('measure'))
    return changes


def comparison_cue(plain):
    return re.search(r'\bso voi\b|\bso\s+(?:ky|thang|tuan|hom|ca|truoc tet)', plain)


def temporal_overrides(spec, question, matches=None):
    text = normalize(question['question'])
    matches = tag(text, question['as_of_date']) if matches is None else matches
    changes = []
    for role, field in [('main','period'), ('compare','compare_period')]:
        rows = [m for m in matches if m.role==role and m.confidence>=.9]
        if len(rows)==1 and (role=='main' or spec.compare_op):
            old = getattr(spec,field)
            # A contained date is only an anchor for an explicitly stated
            # N-day window. Keep the stored range instead of shrinking it.
            if (isinstance(old, PeriodSpec) and old.kind == 'date_range' and
                    rows[0].period.kind == 'day' and old.start <= rows[0].period.date <= old.end and
                    re.search(r'\b\d+\s+ngay\s+(?:ke tu|dau|ngay truoc|lien truoc)', fold(text))):
                continue
            if getattr(spec,field)!=rows[0].period:
                setattr(spec,field,rows[0].period)
                changes.append(field)
    plain = fold(text)
    cue = comparison_cue(plain)
    if cue and not spec.compare_op and spec.output.type=='percent':
        if re.search(r'%|phan tram',plain): spec.compare_op='pct_change'
        elif re.search(r'chenh|(?:hon|kem).*bao nhieu',plain): spec.compare_op='diff'
        if spec.compare_op:
            changes.append('compare_op')
            if spec.compare_op=='diff': spec.output.type='number'
            rows = [m for m in matches if m.role=='compare' and m.confidence>=.9]
            if len(rows)==1:
                spec.compare_period=rows[0].period
                if 'compare_period' not in changes: changes.append('compare_period')
    return changes


def _catalog(shop):
    if '_mention_catalog' in shop.__dict__: return shop._mention_catalog
    choices = set()
    def add(dim, code, name):
        if code is not None and name:
            name = fold(normalize(name))
            from .entities import drop_reason
            if len(name)>=4 and not drop_reason(dim, name, shop.as_of): choices.add((dim,str(code),name))
    for code, row in shop.products.items():
        add('product',code,row.get('name'))
        for alias in row.get('aliases') or []: add('product',code,alias)
        add('category',row.get('category'),row.get('category'))
    for row in shop.tables.get('customers',[]): add('customer',row.get('customer_id'),row.get('name'))
    for row in shop.tables.get('orders',[]):
        add('customer',shop.customer_key(row),row.get('customer_name'))
        add('staff_id',row.get('staff_id') or row.get('staff_name'),row.get('staff_name'))
    shop._mention_catalog = sorted(choices)
    return shop._mention_catalog


def entity_overrides(spec, text, shop):
    """Longest strong mention wins; tied identities and near-ties are skipped."""
    aliases = {'product_id':'product','product_name':'product','customer_id':'customer',
               'customer_name':'customer','staff':'staff_id','staff_name':'staff_id'}
    present = {aliases.get(f.dim,f.dim) for f in [*spec.filters,*spec.entities]}
    present.update(aliases.get(k,k) for k,v in spec.params.items() if v is not None)
    plain = ' '.join(re.findall(r'\w+',fold(normalize(text))))
    words = plain.split()
    found = []
    for dim,code,name in _catalog(shop):
        if dim in present: continue
        name = ' '.join(re.findall(r'\w+',name))
        if len(name)>len(plain)+2 or partial_ratio(name,plain)<90: continue
        n = len(name.split())
        for i in range(len(words)-n+1):
            window = ' '.join(words[i:i+n])
            # Word boundaries prevent a short name matching inside another name.
            if ratio(name,window)>=90 and partial_ratio(name,window)>=90:
                found.append((len(name),ratio(name,window),dim,code,i,i+n))
    exact_categories = {(r[4],r[5]) for r in found if r[2]=='category' and r[1]==100}
    found = [r for r in found if not (r[2]=='product' and (r[4],r[5]) in exact_categories)]
    if not found: return []
    found.sort(reverse=True)
    best = found[0]
    rivals = [r for r in found if r[2:4]!=best[2:4] and r[0]>=best[0]-2 and abs(r[1]-best[1])<8]
    if rivals: raise Ambiguous('Tên thực thể trong câu hỏi không duy nhất')
    spec.filters.append(Filter(dim=best[2],value=best[3]))
    return [best[2]]
