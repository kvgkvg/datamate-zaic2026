"""Capability-based rulebook selection and model-free exemplar retrieval."""
import json
import math
import re
import unicodedata
from collections import Counter
from datetime import date
from engine.catalog import render_catalog
from engine.measures import REGISTRY


def strip_accents(text):
    text = str(text).lower().replace('đ','d')
    return ''.join(c for c in unicodedata.normalize('NFD',text) if not unicodedata.combining(c))


def tokens(text):
    text = ' '.join(re.findall(r'\w+', strip_accents(text)))
    return Counter(re.findall(r'\w+', text) + [text[i:i+3] for i in range(max(0,len(text)-2))])


class Retriever:
    def __init__(self, bank=()):
        self.bank = list(bank)
        if any(row.get('split') != 'train' for row in self.bank):
            raise ValueError('Exemplars must originate from train')
        self.docs = [tokens(row['question']) for row in self.bank]
        df = Counter(k for doc in self.docs for k in doc)
        self.idf = {k: math.log((len(self.docs)+1)/(n+1))+1 for k,n in df.items()}

    def retrieve(self, question, k=6, exclude_id=None):
        query = tokens(question)
        def score(doc):
            dot = sum(query[t]*n*self.idf[t]**2 for t,n in doc.items())
            norm = math.sqrt(sum((n*self.idf[t])**2 for t,n in doc.items()))
            return dot/norm if norm else 0
        ranked = sorted(enumerate(self.docs), key=lambda x:(-score(x[1]),x[0]))
        return [self.bank[i] for i,_ in ranked if self.bank[i].get('id') != exclude_id][:k]


def summarize(shop):
    tables = {}
    for role, rows in shop.tables.items():
        fields = sorted({k for r in rows for k,v in r.items() if v is not None})
        tables[role] = dict(rows=len(rows), fields=fields)
    lists = {}
    for field in ('category','base_unit','unit','payment_method','channel','active_ingredient','is_rx','size','brand'):
        values = sorted({str(r[field]) for rows in shop.tables.values() for r in rows if r.get(field) is not None})
        if values: lists[field] = dict(values=values[:60], total=len(values))
    return dict(tables=tables, values=lists, data_start=str(shop.data_start), data_end=str(shop.data_end),
                confidence=shop.metadata.get('confidence', {}))


def rule_sections(rulebook, summary):
    """Keep general rules including §9; select industry subsections by field keywords."""
    sections = re.split(r'(?m)(?=^#{2,3} )', rulebook)
    keywords = {
        'ca phe': ('size','topping'), 'nha thuoc': ('active_ingredient','is_rx','lots','expiry'),
        'vat lieu xay dung': ('deliveries','delivery_batches','bulk'),
        'me va be': ('brand','diaper','baby'), 'sua xe': ('repair','service','vehicle'),
        'cua hang dien thoai': ('imei','warranty','phone','serial'),
    }
    capabilities = strip_accents(json.dumps(summary, ensure_ascii=False))
    chosen = []
    for section in sections:
        if not section.startswith('### '): chosen.append(section); continue
        title = strip_accents(section.splitlines()[0][4:])
        keys = keywords.get(title, tuple(re.findall(r'\w+', title)))
        if any(re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)',capabilities) for key in keys): chosen.append(section)
    return ''.join(chosen)


def build_messages(question, shop, rulebook, retriever=None, summary=None):
    summary = summary or summarize(shop)
    # Filter field-level requirements as well as missing tables.
    allowed = set()
    for name, measure in REGISTRY.items():
        if all(cap.split('.')[0] in summary['tables'] and
               ('.' not in cap or cap.split('.',1)[1] in summary['tables'][cap.split('.')[0]]['fields'])
               for cap in measure.required_capabilities): allowed.add(name)
    catalog = '\n'.join(line for line in render_catalog(shop).splitlines()
                        if '|' not in line or line.split('|',1)[0] in allowed or line.startswith('SỐ ĐO'))
    system = ('Chỉ xuất một JSON QuerySpec hợp lệ, không tính đáp án, không viết mã. '
              'Nếu khái niệm không có trong danh mục hoặc shop thiếu thông tin: measure="unanswerable", '
              'period={"kind":"all_data"}, params={"reason":"lý do"}. '
              'Giữ tên/mã trong dữ liệu; entities dùng cho tên chưa chắc. '
              'weekday_average_revenue dùng period.kind=weekday với within là kỳ gốc; '
              'weekday 0=thứ Hai. number/percent là số JSON; boolean là true/false; '
              'date YYYY-MM-DD hoặc YYYY-MM; list có thứ tự; table={columns,rows}.\n' + catalog +
              '\nQUY TẮC CỦA SPLIT:\n' + rule_sections(rulebook,summary))
    as_of = question['as_of_date']
    examples = retriever.retrieve(question['question'], exclude_id=question['id']) if retriever else []
    user = dict(as_of=as_of, weekday=date.fromisoformat(as_of).strftime('%A'),
                question=question['question'], shop=summary, exemplars=examples)
    return [dict(role='system',content=system),dict(role='user',content=json.dumps(user,ensure_ascii=False))]
