"""Capability-based rulebook selection and model-free exemplar retrieval."""
import json
import math
import re
import unicodedata
from collections import Counter
from datetime import date
from functools import lru_cache
from engine import QuerySpec
from engine.measures import REGISTRY
from nlu.normalize import normalize
from nlu.temporal import tag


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

    def retrieve(self, question, k=6, exclude_id=None, exclude_business=None):
        query = tokens(question)
        def score(doc):
            dot = sum(query[t]*n*self.idf[t]**2 for t,n in doc.items())
            norm = math.sqrt(sum((n*self.idf[t])**2 for t,n in doc.items()))
            return dot/norm if norm else 0
        ranked = sorted(enumerate(self.docs), key=lambda x:(-score(x[1]),x[0]))
        # exclude_business: leave-shop-out retrieval so train runs mimic unseen shops (no same-shop templates)
        return [self.bank[i] for i,_ in ranked if self.bank[i].get('id') != exclude_id
                and (exclude_business is None or self.bank[i].get('business_id') != exclude_business)][:k]


VALUE_FIELDS = ('category', 'payment_method', 'channel', 'customer_group', 'base_unit',
                'brand', 'size', 'active_ingredient')
PROMPT_BUDGET = 24_000


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def render_summary(summary):
    lines = [f"{role} ({table['rows']} rows): "+','.join(table['fields'])
             for role,table in summary['tables'].items()]
    lines.extend(f"{field} (total={entry['total']}): "+compact(entry['values'])
                 for field,entry in summary.get('values', {}).items())
    lines.append(f"data_start={summary['data_start']};data_end={summary['data_end']}")
    return '\n'.join(lines)


def summarize(shop):
    """Expose capabilities, never entity inventories or profiler confidence."""
    tables, values = {}, {field: set() for field in VALUE_FIELDS}
    for role, rows in shop.tables.items():
        # load_shop exposes aliases for other tables; report each table once.
        if role.startswith('other:') and 'other_'+role[6:] in shop.tables:
            continue
        fields = set()
        for row in rows:
            for field, value in row.items():
                if value is None or field.startswith('x_') or field in ('extra', 'aliases'):
                    continue
                fields.add(field)
                if field in values:
                    values[field].add(str(value))
            # Coffee sizes can be encoded in product names; expose only the size.
            if role == 'products':
                match = re.search(r'\(([ML])\)\s*$', str(row.get('name', '')), re.I)
                if match:
                    values['size'].add(match.group(1).upper())
        tables[role] = dict(rows=len(rows), fields=sorted(fields))
    summary = dict(tables=tables,
                   values={f: dict(values=sorted(v)[:15], total=len(v)) for f,v in values.items() if v},
                   data_start=str(shop.data_start), data_end=str(shop.data_end))
    # Values are hints only; retain counts and complete capability lists under pressure.
    while len(render_summary(summary)) > 1500:
        candidates = [v['values'] for v in summary['values'].values() if v['values']]
        if not candidates:
            break
        max(candidates, key=lambda v: len(compact(v))).pop()
    return summary


# Fixed paraphrase of §2, independent of shop identity and question.
TIME_SUMMARY = (
    '2. Thời gian: as_of_date là hôm nay; bỏ phát sinh tương lai. '
    'Phát sinh ngày X chỉ trong ngày; tồn/nợ đến X tích lũy từ đầu dữ liệu tới hết X. '
    'Khoảng gồm hai đầu; N ngày gần nhất gồm hôm nay. Trên/dưới N loại N, từ N gồm N. '
    'Tuần bắt đầu thứ Hai: tuần này đến hôm nay, tuần trước đủ Hai–Chủ nhật. '
    'Tháng M/Y đủ tháng; tháng này đến hôm nay, so tháng trước cùng số ngày (chặn cuối tháng). '
    'Đầu năm tới nay: 01/01–hôm nay. Tháng/quý thiếu năm: năm nay nếu không ở tương lai, '
    'nếu sau hôm nay dùng năm trước; quý dương lịch. '
    'Tết Y: 23 Chạp năm âm Y−1 tới 10 Giêng Y, tra calendar.csv; trước Tết là cùng số ngày liền trước. '
    'Ca sáng 06:00–13:59, chiều 14:00–21:59 theo giờ tạo đơn; so chiều với sáng lấy sáng làm mốc.'
)

INDUSTRIES = {
    'ca phe': ('size', 'topping'),
    'nha thuoc': ('lots', 'is_rx', 'rx', 'active_ingredient', 'expiry'),
    'vat lieu xay dung': ('deliveries', 'delivery_batches'),
    'dien thoai': ('imei', 'trade_in', 'trade-in'),
    'sua xe': ('repair', 'repair tickets', 'repair_tickets', 'vehicle_repair'),
    'me va be': ('voucher', 'vouchers', 'voucher_id', 'points', 'loyalty_points', 'size bim', 'size_bim', 'bim', 'diaper'),
}


def industry_for(title):
    title = strip_accents(title).replace('&', 'va')
    return next((industry for industry in INDUSTRIES if industry in title), None)


@lru_cache(maxsize=8)
def rule_rows(rulebook):
    """Index individual Markdown rows/bullets with their section path."""
    rows, section, subsection = [], '', ''
    for line in rulebook.splitlines():
        line = line.strip()
        if line.startswith('## '):
            section, subsection = line[3:], ''
            continue
        if line.startswith('### '):
            subsection = line[4:]
            continue
        if not line or line.startswith('#'):
            continue
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if all(re.fullmatch(r'[: -]+', c) for c in cells):
                continue
            if cells[0] in ('Luật', 'Cách nói', 'Tên gọi', 'Cách ghi', 'type', 'Từ'):
                continue
            line = ': '.join(cells)
        elif line.startswith(('- ', '* ')):
            line = line[2:]
        # Short prose rules are also useful in sections without Markdown tables.
        title = section + (' / '+subsection if subsection else '')
        rows.append((title, line, industry_for(subsection)))
    return tuple(rows)


def rule_sections(rulebook, summary, question=''):
    """Top eight BM25 word/character-ngram rows plus applicable industry rows."""
    capabilities = strip_accents(compact(summary))
    capabilities += ' '+capabilities.replace('_', ' ').replace('-', ' ')
    matched = {industry for industry, keys in INDUSTRIES.items()
               if any(re.search(r'(?<!\w)'+re.escape(key)+r'(?!\w)', capabilities) for key in keys)}
    sizes = summary.get('values', {}).get('size', {}).get('values', [])
    if not any(str(size).strip('() ').upper() in ('M', 'L') for size in sizes):
        matched.discard('ca phe')
    rows = [r for r in rule_rows(rulebook)
            if not re.match(r'^2[.\s]', r[0]) and (r[2] is None or r[2] in matched)]
    docs = [tokens(title+' '+rule) for title,rule,_ in rows]
    query = tokens(question)
    df = Counter(term for doc in docs for term in doc)
    avg = sum(sum(doc.values()) for doc in docs)/max(1,len(docs)) or 1
    def score(doc):
        length = sum(doc.values())
        return sum(math.log(1+(len(docs)-df[t]+.5)/(df[t]+.5)) *
                   doc[t]*2.2/(doc[t]+1.2*(.25+.75*length/avg))
                   for t in query if t in doc)
    ranked = sorted(range(len(rows)), key=lambda i: (-score(docs[i]), i))[:8]
    chosen = set(ranked) | {i for i,r in enumerate(rows) if r[2] in matched}
    return TIME_SUMMARY+'\n'+'\n'.join(f'[{title}] {rule}' for i,(title,rule,_) in enumerate(rows) if i in chosen)


def available_measures(summary):
    tables = summary['tables']
    alternatives = {'stock_at_end': any(t in tables for t in ('stock', 'stock_ledger')),
                    'other_tables': any(t.startswith(('other_', 'other:')) for t in tables)}
    return sorted(name for name, measure in REGISTRY.items()
                  if alternatives.get(name, True)
                  if all(cap.split('.')[0] in summary['tables'] and
                         ('.' not in cap or cap.split('.',1)[1] in summary['tables'][cap.split('.')[0]]['fields'])
                         for cap in measure.required_capabilities))


def available_dims(summary):
    fields = {f for table in summary['tables'].values() for f in table['fields']}
    aliases = {'product': ('product_id','product_name','product'),
               'customer': ('customer_id','customer_name','customer'),
               'staff': ('staff_id','staff_name'), 'staff_id': ('staff_id','staff_name')}
    return sorted(fields | {'day','month','week','hour'} |
                  {dim for dim, sources in aliases.items() if fields.intersection(sources)})


def request_schema(summary):
    """Constrain a fresh QuerySpec schema; keep all other validation unchanged."""
    schema = QuerySpec.model_json_schema()
    measures, dims = available_measures(summary), available_dims(summary)
    schema['properties']['measure']['enum'] = measures+['unanswerable']
    schema['$defs']['Filter']['properties']['dim']['enum'] = dims
    for name in ('ValueOutput', 'Series'):
        schema['$defs'][name]['properties']['measure']['enum'] = measures
    schema['properties']['group_by']['items']['enum'] = dims
    # rank.by remains nullable, as in QuerySpec.
    schema['$defs']['Rank']['properties']['by']['anyOf'][0]['enum'] = sorted(set(dims+measures+['code']))
    from engine.repair import required_nullable_schema
    return required_nullable_schema(schema)


def build_messages(question, shop, rulebook, retriever=None, summary=None):
    summary = summary if summary is not None else summarize(shop)
    catalog = '\n'.join(f'{name}: {REGISTRY[name].description_vi}' for name in available_measures(summary))
    catalog += '\nCHIỀU: '+', '.join(available_dims(summary))
    system = ('Chỉ xuất một JSON QuerySpec hợp lệ, không tính đáp án, không viết mã. '
              'Xuất JSON compact trên một dòng, không thụt lề hay khoảng trắng ngoài chuỗi. '
              'reduction=null trừ khi cần phép giảm tập hợp/nhóm/chuỗi. '
              'reduction={op:count} đếm phần tử của collection (unsold_items/expiring_lots/out_of_stock_items), output number; '
              'distinct_by=product để đếm mặt hàng khác nhau trong collection, null để đếm dòng/lô. '
              'Đếm nhóm thỏa điều kiện: measure là số đo mỗi nhóm, group_by chiều cần đếm, threshold điều kiện tổng hợp, '
              'reduction={op:count}, output number. Ví dụ đếm khách mua đủ số đơn: order_count, group_by customer; '
              'đếm mặt hàng có đủ số đơn khác nhau: order_count, group_by product; đếm ngày đạt doanh thu: revenue, group_by day. '
              'Tỉ lệ nhóm thỏa điều kiện trên tất cả nhóm có phát sinh cùng kỳ/bộ lọc: reduction={op:percent}, output percent; '
              'không dùng compare_op=share_of_total cho tỉ lệ số nhóm. '
              'Có phần tử/nhóm nào thỏa điều kiện: reduction={op:any}, output boolean. '
              'Chuỗi tăng/giảm liên tục: series order asc hoặc outputs theo thời gian, reduction={op:increasing|decreasing}, '
              'output boolean; so sánh nghiêm ngặt mọi cặp liền kề, cần ít nhất hai kỳ. '
              'Không kết hợp reduction với rank hoặc compare_op/compare_to/compare_period. '
              'outputs và series phải là null trừ khi đáp án là list gồm nhiều giá trị hoặc reduction increasing/decreasing; '
              'với number/percent/date/string/table luôn đặt outputs=null, series=null. '
              'CHỈ dùng measure="unanswerable" khi kỳ hoàn toàn ngoài dữ liệu hoặc profile cho thấy '
              'khái niệm không được ghi trong bất cứ nguồn nào. Lỗi engine/chiều chưa hỗ trợ không là thiếu thông tin. '
              'Nếu thiếu dữ liệu cho số đo đã biết, ghi params.capability_measure để engine kiểm chứng; reason không là bằng chứng. '
              'Với giới tính/địa chỉ/nhân viên, ghi params.capability_concept=gender/address/staff_id để kiểm tra profile. '
              'Khi unanswerable: period={"kind":"all_data"}, params={"reason":"lý do"}. '
              'Giữ tên/mã từ câu hỏi; entities chỉ dùng product/category/customer/staff/supplier/active_ingredient/brand; bỏ danh từ chung, kỳ và số đo. '
              '“trả bằng / thanh toán bằng / trả qua / chuyển khoản / tiền mặt / COD / ck” là payment_method trong filters, không phải status=returned. '
              '“ngày/tháng/tuần/giờ/mặt hàng/khách/nhân viên/nhà cung cấp nào ... nhất” -> '
              'group_by=day/month/week/hour/product/customer/staff_id/supplier, rank k=1, '
              'order desc cho cao/nhiều nhất, asc cho thấp/ít nhất; output date/date_month/string hoặc number cho giờ. '
              '“top N / N ... nhiều nhất” -> rank k=N, output list (table nếu hỏi kèm giá trị). '
              '“trung bình mỗi đơn / giá trị trung bình một đơn” -> avg_order_value. '
              '“chiếm/đóng góp bao nhiêu % doanh thu” của nhóm hàng/sản phẩm -> revenue + '
              'filter + share_of_total; customer_group_share chỉ cho nhóm khách. '
              'MẪU SO SÁNH (quy tắc chung): “Doanh thu tăng/giảm bao nhiêu %” -> '
              'measure=revenue, compare_op=pct_change, output.type=percent; '
              '“Số đơn chênh lệch/hơn kém bao nhiêu” -> measure=order_count, compare_op=diff; '
              '“Doanh thu nhóm chiếm bao nhiêu %” -> measure=revenue, compare_op=share_of_total. '
              'So kỳ trước: compare_to={kind:previous}, compare_period=null; engine tính cửa sổ. '
              'Cùng kỳ năm trước: compare_to={kind:same_period_last_year}; trước Tết: kind=before_tet; '
              'ca chiều với sáng: kind=morning, period shift afternoon. '
              'Hiệu ứng tăng giá: measure=qty_sold_base, compare_to={kind:price_increase,n:N,new_price:giá mới}, '
              'period chứa ngày tăng hoặc all_data nếu không ghi ngày; lọc mặt hàng. Engine tra bảng giá, '
              'lấy N ngày kể từ lần tăng đầu lên giá đó và N ngày ngay trước, bỏ huỷ/trả. '
              'Không dùng compare_period đồng thời compare_to. '
              'Nhiều số theo thứ tự câu hỏi: outputs=[{measure,period,filters},...] và output list; '
              'mỗi output là một số, filters bổ sung bộ lọc chung. '
              'Chuỗi N tháng/tuần/ngày: series={measure,unit:month|week|day,count:N,end:YYYY-MM-DD,order:asc|desc}; '
              'asc cũ tới mới; end xác định kỳ cuối, kỳ tháng/tuần đủ kỳ. Không dùng outputs cùng series. '
              'Tồn theo đơn vị lớn: stock_in_big_units, output list [nguyên,lẻ cơ bản]. '
              'Danh sách có số đo giảm dần, hoà mã tăng; hạn dùng sớm nhất mỗi hàng trước, hoà mã; '
              'không có số đo: rank.by=code, theo mã tăng. '
              'Không dùng output percent cho một số tiền/số lượng tuyệt đối. '
              'weekday_average_revenue dùng period.kind=weekday với within là kỳ gốc; '
              'weekday 0=thứ Hai. number/percent là số JSON; boolean true/false; '
              'date YYYY-MM-DD hoặc YYYY-MM; list có thứ tự; table={columns,rows}. '
              'Khi cần danh sách tên từ bảng, output.type=list; output.columns chọn một cột, '
              'nếu không chọn dùng cột đầu, giữ nguyên thứ tự dòng.\n' + catalog +
              '\nQUY TẮC CỦA SPLIT:\n' + rule_sections(rulebook,summary,question['question']))
    as_of = question['as_of_date']
    examples = retriever.retrieve(question['question'], k=6, exclude_id=question['id'],
                                  exclude_business=question['business_id'] if getattr(retriever, 'leave_shop_out', False) else None) if retriever else []
    examples = [dict(question=e['question'], as_of=e['as_of'], spec=e['spec']) for e in examples]
    user = dict(as_of=as_of, weekday=date.fromisoformat(as_of).strftime('%A'),
                question=question['question'], normalized_question=normalize(question['question']),
                **{'Kỳ nhận diện': [m.to_dict(as_of, data_start=shop.data_start, data_end=shop.data_end)
                                    for m in tag(question['question'],as_of)]},
                shop=render_summary(summary), exemplars=examples)
    messages = [dict(role='system',content=system), dict(role='user',content=compact(user))]
    size = sum(len(m['content']) for m in messages)
    assert size <= PROMPT_BUDGET, f'Prompt budget exceeded: {size} > {PROMPT_BUDGET} chars'
    return messages
