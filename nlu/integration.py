"""Question-only corrections shared by live execution and stored-spec replay."""
import re
import json
from types import SimpleNamespace
from rapidfuzz.fuzz import partial_ratio, ratio
from engine.query import Filter, QuerySpec
from engine.period import PeriodSpec
from engine.repair import repair_spec
from engine.errors import Ambiguous
from .normalize import normalize, fold
from .temporal import tag


def parse_question_sample(row, question):
    """Apply temporal evidence before final validation, including missing months.

    Only temporal/output fields are adapted here. The complete QuerySpec is
    validated normally afterwards; unrelated invalid model fields still fail.
    """
    raw = json.loads(row['content']) if row.get('content') else row['spec']
    cleaned, repairs = repair_spec(raw)
    def period(value):
        try: return PeriodSpec.model_validate(value) if value is not None else None
        except ValueError: return value
    output = dict(cleaned.get('output') or {})
    adapter = SimpleNamespace(period=period(cleaned.get('period')),
                              compare_period=period(cleaned.get('compare_period')),
                              compare_op=cleaned.get('compare_op'),
                              output=SimpleNamespace(type=output.get('type','number')))
    changes = temporal_overrides(adapter,question)
    for field in ('period','compare_period'):
        value = getattr(adapter,field)
        if isinstance(value,PeriodSpec): value = value.model_dump(mode='json',exclude_none=True)
        cleaned[field] = value
    cleaned['compare_op'] = adapter.compare_op
    output['type'] = adapter.output.type
    cleaned['output'] = output
    return QuerySpec.model_validate(cleaned), repairs, changes


def temporal_overrides(spec, question, matches=None):
    text = normalize(question['question'])
    matches = tag(text, question['as_of_date']) if matches is None else matches
    changes = []
    for role, field in [('main','period'), ('compare','compare_period')]:
        rows = [m for m in matches if m.role==role and m.confidence>=.9]
        if len(rows)==1 and (role=='main' or spec.compare_op):
            if getattr(spec,field)!=rows[0].period:
                setattr(spec,field,rows[0].period)
                changes.append(field)
    plain = fold(text)
    cue = re.search(r'\bso voi\b|\bso\s+(?:ky|thang|tuan|hom|ca|truoc tet)',plain)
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
            if len(name)>=4: choices.add((dim,str(code),name))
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
    if not found: return []
    found.sort(reverse=True)
    best = found[0]
    rivals = [r for r in found if r[2:4]!=best[2:4] and r[0]>=best[0]-2 and abs(r[1]-best[1])<8]
    if rivals: raise Ambiguous('Tên thực thể trong câu hỏi không duy nhất')
    spec.filters.append(Filter(dim=best[2],value=best[3]))
    return [best[2]]
