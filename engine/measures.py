"""Rulebook measures and their capability/format metadata.

Functions accept canonical dimension filters; they never inspect question text.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from .core import day
from .errors import Unanswerable
from .period import Period, Comparator


def rounded(value, places=0):
    n = Decimal(str(value)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    return int(n) if places == 0 else float(n)


def divide(a, b):
    if not b: raise Unanswerable('Mẫu số bằng 0')
    return a/b


def select(rows, filters=()):
    for f in filters:
        if hasattr(f, 'model_dump'): f = f.model_dump()
        dim, op = f['dim'], f.get('op', 'eq')
        val = f.get('values') if f.get('values') is not None else f.get('value')
        from .filtering import filter_value
        val = filter_value(dim, val)
        if rows and all(dim not in r for r in rows): raise Unanswerable(f'Thiếu chiều {dim}')
        if op in ('in', 'not_in'):
            rows = [r for r in rows if (r.get(dim) in val) == (op == 'in')]
        elif op == 'contains': rows = [r for r in rows if val in (r.get(dim) or '')]
        else: rows = [r for r in rows if r.get(dim) is not None and Comparator(op).test(r[dim], val)]
    return rows


def total(rows, field):
    from .conventions import rows_once
    rows = rows_once(rows, field)
    if any(r.get(field) is None for r in rows): raise Unanswerable(f'Thiếu {field}')
    return sum(r[field] for r in rows)


@dataclass(frozen=True)
class Measure:
    name: str
    description_vi: str
    required_capabilities: tuple[str, ...]
    output_kind: str
    default_aggregation: str
    function: object


REGISTRY = {}


def measure(description, requires=(), kind='money', aggregation='sum'):
    def register(fn):
        REGISTRY[fn.__name__] = Measure(fn.__name__, description, tuple(requires), kind, aggregation, fn)
        return fn
    return register


def evaluate(name, shop, period, filters=(), **params):
    if name not in REGISTRY: raise Unanswerable(f'Số đo chưa định nghĩa: {name}')
    m = REGISTRY[name]
    for cap in m.required_capabilities:
        table, _, field = cap.partition('.')
        rows = shop.require(table)
        if field and rows and not any(r.get(field) is not None for r in rows):
            raise Unanswerable(f'Thiếu {table}.{field}')
    from .vector import fast, UNSUPPORTED
    value = fast(name, shop, period, filters, **params)
    return m.function(shop, period, filters, **params) if value is UNSUPPORTED else value


def sales(s, p, f=(), goods=False, all_status=False):
    rows = s.lines(p, all_status=all_status)
    return select([r for r in rows if not goods or r['is_goods']], f)


def orders(s, p, f=(), all_status=False):
    rows = s.all_orders(p) if all_status else s.eligible_orders(p)
    # Product/category filters select orders containing matching goods, without multiplying orders.
    dims = {'product', 'product_id', 'product_name', 'category', 'base_unit', 'size', 'brand', 'active_ingredient', 'is_rx'}
    lf = [x for x in f if (x.dim if hasattr(x, 'dim') else x['dim']) in dims]
    of = [x for x in f if x not in lf]
    if lf:
        ids = {r['order_id'] for r in sales(s, p, lf, goods=True, all_status=all_status)}
        rows = [r for r in rows if r['order_id'] in ids]
    return select(rows, of)


@measure('Doanh thu/tiền bán thành tiền dòng, gồm phí phục vụ; bỏ huỷ và trả. Nhóm hàng chiếm/đóng góp %: share_of_total với filter.', ('orders', 'lines'))
def revenue(s, p, f=(), **kw):
    from .vector import fast
    return fast('revenue',s,p,f)


@measure('Số đơn không huỷ, không trả.', ('orders',), 'count', 'count')
def order_count(s, p, f=(), **kw):
    from .vector import fast
    return fast('order_count',s,p,f)


@measure('Số đơn huỷ theo ngày đặt.', ('orders',), 'count', 'count')
def cancelled_order_count(s, p, f=(), **kw): return sum(r['status'] == 'cancelled' for r in orders(s, p, f, True))


@measure('Số đơn trả hàng, gồm trả một phần.', ('orders',), 'count', 'count')
def returned_order_count(s, p, f=(), **kw): return sum(r['status'] == 'returned' for r in orders(s, p, f, True))


@measure('Phần trăm đơn huỷ trên mọi trạng thái.', ('orders',), 'percent', 'ratio')
def cancel_rate(s, p, f=(), **kw): return 100*divide(cancelled_order_count(s,p,f),len(orders(s,p,f,True)))


@measure('Trung bình mỗi đơn/giá trị trung bình một đơn: doanh thu chia số đơn; làm tròn nửa lên đồng.', ('orders','lines'), 'money', 'average')
def avg_order_value(s,p,f=(),**kw): return rounded(divide(revenue(s,p,f), order_count(s,p,f)))


@measure('Số lượng cơ bản, chỉ hàng có đúng đơn vị cơ bản nếu lọc.', ('lines',), 'qty')
def qty_sold_base(s,p,f=(),unit=None,**kw):
    rows = sales(s,p,f,True)
    if unit is not None:
        if any(r.get('base_unit') is None for r in rows): _missing('base_unit')
        rows = [r for r in rows if r.get('base_unit') == unit]
    return total(rows,'qty_base')


@measure('Khách có mua, loại khách vãng lai.', ('orders',), 'count', 'distinct')
def distinct_customers(s,p,f=(),**kw): return len({r['customer'] for r in orders(s,p,f) if r['customer']})


@measure('Khách mua lần đầu trong kỳ, không phải ngày đăng ký.', ('orders',), 'count', 'distinct')
def new_customers(s,p,f=(),**kw):
    first = {}
    for r in s.eligible_orders(s.history()):
        if r['customer']: first[r['customer']] = min(first.get(r['customer'],s.as_of),day(r['order_date']))
    return len({r['customer'] for r in orders(s,p,f) if r['customer'] and p.contains(first[r['customer']])})


@measure('Số đơn khách định danh chia số khách đã mua.', ('orders',), 'qty','average')
def orders_per_customer(s,p,f=(),**kw):
    return divide(sum(bool(r['customer']) for r in orders(s,p,f)),distinct_customers(s,p,f))


@measure('Giá vốn dòng theo đơn vị bán, không tính lại từ lô.', ('lines.cost_per_unit',))
def cogs(s,p,f=(),**kw):
    rows = sales(s,p,f,True)
    total(rows, 'qty'); total(rows, 'cost_per_unit')
    return sum(r['qty']*r['cost_per_unit'] for r in rows)


def _missing(field): raise Unanswerable(f'Thiếu {field}')


@measure('Doanh thu trừ giá vốn dòng bán.', ('lines.cost_per_unit',))
def gross_profit(s,p,f=(),**kw): return revenue(s,p,f)-cogs(s,p,f)


@measure('Lãi gộp trừ mọi chi phí tháng.', ('expenses.amount','lines.cost_per_unit'))
def net_profit(s,p,f=(),**kw):
    rows = []
    for r in s.tables['expenses']:
        if r.get('date'):
            if day(r['date']) <= s.as_of and p.contains(day(r['date'])): rows.append(r)
        elif r.get('month'):
            if p.start.strftime('%Y-%m') <= str(r['month'])[:7] <= min(p.end,s.as_of).strftime('%Y-%m'): rows.append(r)
        else: _missing('expenses.date/month')
    return gross_profit(s,p,f)-total(rows,'amount')


def purchases(s,p,f): return select([r for r in s.dated('purchases','date',p) if r.get('status') != 'cancelled'],f)


@measure('Tiền phiếu nhập không huỷ, gồm nhập đầu kỳ.', ('purchases',))
def purchase_total(s,p,f=(),**kw):
    rows = purchases(s,p,f)
    if all(r.get('line_amount') is not None for r in rows): return total(rows,'line_amount')
    receipts = {}
    for r in rows:
        if r.get('receipt_id') is None or r.get('receipt_total') is None: _missing('purchase amount')
        receipts[r['receipt_id']] = r['receipt_total']
    return sum(receipts.values())


@measure('Số phiếu nhập phân biệt, bỏ huỷ.', ('purchases.receipt_id',),'count','distinct')
def purchase_count(s,p,f=(),**kw): return len({r['receipt_id'] for r in purchases(s,p,f)})


@measure('Giá nhập bình quân theo lượng nhập và đơn vị nhập.', ('purchases.qty','purchases.unit_price'),'money','average')
def avg_purchase_price(s,p,f=(),**kw):
    rows = purchases(s,p,f)
    total(rows,'qty'); total(rows,'unit_price')
    if len({r.get('unit') for r in rows}) > 1: raise Unanswerable('Cần lọc một đơn vị nhập')
    return divide(sum(r['qty']*r['unit_price'] for r in rows),total(rows,'qty'))


def debt_rows(s,p,f=()):
    cutoff = min(p.end,s.as_of)
    derived = [x for x in f if (x.dim if hasattr(x,'dim') else x['dim']) in ('outstanding','debt_age')]
    rows = orders(s,s.history(cutoff),[x for x in f if x not in derived],True)
    rows = [r for r in rows if r['status'] != 'cancelled' and r.get('payment_method') != 'cod' and not r.get('is_marketplace')]
    s.require('payments','pay_date','amount')
    result = []
    for r in rows:
        if r.get('payable_total') is None: _missing('payable_total')
        payments = [x for x in s.payments_by_order.get(r['order_id'], []) if day(x['pay_date']) <= cutoff and x['amount'] > 0]
        # Payment ledger is authoritative; paid_at_order is used only when ledger lacks same-day receipts.
        paid = sum(x['amount'] for x in payments)
        if not any(day(x['pay_date']) == day(r['order_date']) for x in payments): paid += r.get('paid_at_order') or 0
        balance = r['payable_total']-paid
        if balance > 0: result.append(dict(r, outstanding=balance, debt_age=(cutoff-day(r['order_date'])).days))
    return select(result,derived)


@measure('Nợ dương đến hết ngày, gồm trả hàng; bỏ COD và sàn.', ('orders','payments'))
def debt_outstanding_at(s,p,f=(),**kw): return total(debt_rows(s,p,f),'outstanding')


@measure('Tuổi nợ từ ngày đặt, chỉ đơn còn nợ.', ('orders','payments'),'count','max')
def debt_age(s,p,f=(),**kw):
    rows=debt_rows(s,p,f)
    if not rows: raise Unanswerable('Không có đơn còn nợ')
    return max(r['debt_age'] for r in rows)


@measure('Nợ mới sau trừ tiền trả cùng ngày mua.', ('orders','payments'))
def new_debt(s,p,f=(),**kw):
    result=0
    s.require('payments','pay_date','amount')
    for r in orders(s,p,f,True):
        if r['status']=='cancelled' or r.get('payment_method')!='debt' or r.get('is_marketplace'): continue
        if r.get('payable_total') is None: _missing('payable_total')
        payments=[x['amount'] for x in s.payments_by_order.get(r['order_id'], []) if day(x['pay_date'])==day(r['order_date']) and x['amount']>0]
        result+=max(0,r['payable_total']-(sum(payments) if payments else r.get('paid_at_order') or 0))
    return result


@measure('Thu nợ sau ngày mua; không trừ hoàn tiền.', ('orders','payments'))
def debt_collected(s,p,f=(),**kw):
    ids={r['order_id']:r for r in orders(s,s.history(),f,True) if r['status']!='cancelled' and r.get('payment_method')=='debt' and not r.get('is_marketplace')}
    rows=s.dated('payments','pay_date',p); total(rows,'amount')
    return sum(r['amount'] for r in rows if r.get('order_id') in ids and r.get('amount',0)>0 and day(r['pay_date'])>day(ids[r['order_id']]['order_date']))


def stock_rows(s,p,f=()):
    from datetime import datetime, time
    cutoff=min(p.end,s.as_of)
    snapshots=s.tables.get('stock',[])
    ledger=s.tables.get('stock_ledger')
    if not snapshots and ledger is None: raise Unanswerable('Thiếu bảng tồn kho')
    keys={r.get('product') for r in snapshots+(ledger or [])}
    # Snapshots may use recorded names while the catalogue uses product IDs.
    def product_key(k):
        product = s.product(k)
        return product.get('product_id') or k
    candidates=select([dict(s.product(k),product=product_key(k)) for k in keys],f)
    result=[]
    for product in candidates:
        key=product['product']; anchors=[]; changes=[]
        for r in snapshots:
            if product_key(r.get('product'))!=key: continue
            if r.get('as_of') is None: _missing('stock.as_of')
            d=day(r['as_of'])
            if d<=cutoff and (ledger is not None or d==cutoff):
                if r.get('qty_base') is None: _missing('stock.qty_base')
                anchors.append((datetime.combine(d,time.max),r['qty_base']))
        for r in ledger or []:
            if product_key(r.get('product'))!=key: continue
            if r.get('ts') is None: _missing('stock_ledger.ts')
            ts=datetime.fromisoformat(str(r['ts']))
            if ts.date()>cutoff: continue
            changes.append((ts,r))
            if r.get('balance') is not None: anchors.append((ts,r['balance']))
        if not anchors: raise Unanswerable('Không có tồn gốc tại ngày hỏi')
        ts,qty=max(anchors,key=lambda a:a[0])
        qty+=total([r for t,r in changes if t>ts],'delta')
        result.append(dict(product,qty_base=qty))
    if not result and not f: raise Unanswerable('Không có tồn tại ngày hỏi')
    return result


@measure('Tồn hết ngày theo ảnh chụp hoặc sổ kho.', (), 'qty')
def stock_at_end(s,p,f=(),**kw): return total(stock_rows(s,p,f),'qty_base')


@measure('Tồn dương nhân giá vốn cơ bản trong danh mục.', ('products.cost_base',))
def stock_value(s,p,f=(),**kw):
    rows=[r for r in stock_rows(s,p,f) if r.get('qty_base') is not None and r['qty_base']>0]
    total(rows,'cost_base')
    return sum(r['qty_base']*r['cost_base'] for r in rows)


@measure('Hàng mua để bán có tồn cuối ngày bằng 0.', ('products.is_made_to_order',),'name','list')
def out_of_stock_items(s,p,f=(),**kw):
    rows=[r for r in stock_rows(s,p,f) if r['qty_base']==0]
    if any(r.get('is_made_to_order') is None for r in rows): _missing('is_made_to_order')
    return [r for r in rows if not r['is_made_to_order']]


@measure('Tồn đơn vị lớn nguyên và phần lẻ cơ bản.', ('unit_conversions',),'qty','list')
def stock_in_big_units(s,p,f=(),unit=None,**kw):
    rows=stock_rows(s,p,f)
    if len(rows)!=1: raise Unanswerable('Cần chọn một mặt hàng')
    r=rows[0]
    units = {x.get('unit') for x in s.tables['unit_conversions'] if x.get('unit') is not None}
    factors = []
    for candidate in units if unit is None else [unit]:
        try:
            factor = s.factor(r['product'],candidate)
        except Unanswerable:
            continue
        if factor > 1: factors.append(factor)
    if not factors: raise Unanswerable('Thiếu đơn vị lớn')
    factor=max(factors); qty=r['qty_base']
    return [int(qty//factor),qty%factor]


@measure('Đã từng bán trước kỳ nhưng không bán trong kỳ.', ('lines',),'name','list')
def unsold_items(s,p,f=(),**kw):
    old=Period(s.data_start,p.start-timedelta(days=1))
    before={r['product']:r for r in sales(s,old,f,True)}
    now={r['product'] for r in sales(s,p,f,True)}
    return [dict(s.product(k),product=k) for k in before.keys()-now]


@measure('Giá dòng trước giảm theo cơ bản; gồm huỷ, trả.', ('lines.unit_price',),'money','distinct')
def price_on(s,p,f=(),**kw):
    rows=sales(s,p,f,True,True)
    total(rows,'unit_price')
    prices={r['unit_price']/s.factor(r['product'],r.get('unit')) for r in rows}
    if len(prices)!=1: raise Unanswerable('Không có một giá duy nhất trong kỳ')
    return prices.pop()


@measure('Lượng sau và trước lần tăng đầu tiên lên cùng giá.', ('price_history',),'qty','list')
def price_increase_effect(s,p,f=(),n=7,new_price=None,**kw):
    from .comparison import price_event
    r=price_event(s,p,f,new_price)
    d=day(r['effective_date']); ff=[{'dim':'product','value':r['product']}]
    return [qty_sold_base(s,Period(d,d+timedelta(days=n-1)),ff), qty_sold_base(s,Period(d-timedelta(days=n),d-timedelta(days=1)),ff)]


def lot_rows(s,p,f=(),n=None):
    d=min(p.end,s.as_of)
    s.require('lots','expiry','received_date')
    result=[]
    for r in s.tables['lots']:
        if day(r['received_date'])>d or day(r['expiry'])<d: continue
        if n is not None and day(r['expiry'])>d+timedelta(days=n): continue
        if r.get('qty_remaining') is not None:
            if r.get('as_of') is None or day(r['as_of'])!=d: raise Unanswerable('Tồn lô thiếu ngày chụp')
            qty=r['qty_remaining']
        else:
            s.require('line_lots','qty')
            if r.get('qty_in') is None: _missing('qty_in')
            used=0
            for x in s.tables['line_lots']:
                if x.get('lot_id')!=r.get('lot_id'): continue
                o=s.order_map.get(x.get('order_id'))
                if o is None: raise Unanswerable('Phân bổ lô thiếu đơn')
                if day(o['order_date'])<=d and o['status'] not in ('cancelled','returned'): used+=x['qty']
            qty=r['qty_in']-used
        if qty>0: result.append(dict(s.product(r['product']),**r,qty_remaining=qty))
    return select(result,f)


@measure('Lô còn tồn có hạn từ hôm nay đến D+N, gồm hai đầu.', ('lots',),'name','list')
def expiring_lots(s,p,f=(),n=30,**kw): return lot_rows(s,p,f,n)


@measure('Giá trị lô còn tồn theo giá nhập của chính lô.', ('lots.unit_cost',))
def expiring_lots_value(s,p,f=(),n=30,**kw):
    rows=lot_rows(s,p,f,n); total(rows,'unit_cost')
    return sum(r['qty_remaining']*r['unit_cost'] for r in rows)


@measure('Lô còn tồn chưa quá hạn, hạn sớm nhất.', ('lots',),'date','min')
def nearest_expiry_lot(s,p,f=(),**kw):
    rows=lot_rows(s,p,f)
    if not rows: raise Unanswerable('Không có lô còn tồn chưa quá hạn')
    return min(rows,key=lambda r:(day(r['expiry']),str(r.get('lot_id'))))


@measure('Tỉ trọng doanh thu kê đơn trên toàn doanh thu.', ('products.is_rx',),'percent','ratio')
def rx_share(s,p,f=(),**kw): return 100*divide(revenue(s,p,list(f)+[{'dim':'is_rx','value':True}]),revenue(s,p,f))


@measure('Doanh thu hoạt chất đúng nguyên chuỗi danh mục.', ('products.active_ingredient',))
def ingredient_revenue(s,p,f=(),ingredient=None,**kw):
    return revenue(s,p,list(f)+([{'dim':'active_ingredient','value':ingredient}] if ingredient is not None else []))


@measure('Doanh thu món kết thúc (M)/(L), không phân biệt hoa thường.', ('products',))
def size_revenue(s,p,f=(),size='M',**kw):
    return total([r for r in sales(s,p,f) if (r.get('product_name') or '').rstrip().casefold().endswith(f'({size.casefold()})')],'line_amount')


@measure('Số đợt giao/chuyến giao: mỗi đợt mỗi đơn, gộp các dòng hàng; theo ngày giao, gồm đơn sau đó trả.', ('deliveries.delivery_date',),'count','count')
def delivery_batches(s,p,f=(),**kw):
    rows = select(s.dated('deliveries','delivery_date',p),f)
    # A batch can have several product lines. Every batch of every order counts.
    if any(r.get('order_id') is None or r.get('batch_no') is None for r in rows):
        raise Unanswerable('Thiếu khóa đợt giao order_id/batch_no')
    return len({(r['order_id'],r['batch_no']) for r in rows})


@measure('Doanh thu theo giờ tạo đơn trong ca.', ('orders.order_ts','lines'))
def shift_revenue(s,p,f=(),shift='morning',**kw):
        return revenue(s,replace(p,hours=(6,13) if shift=='morning' else (14,21)),f)


def winner(rows,field,value_field=None,k=None):
    counts={}
    for r in rows:
        key=r.get(field)
        if key is None: continue
        counts.setdefault(key,set() if value_field else 0)
        if value_field: counts[key].add(r[value_field])
        else: counts[key]+=1
    if not counts: raise Unanswerable('Không có đối tượng phù hợp')
    ranked = sorted(counts,key=lambda k:(-len(counts[k]) if value_field else -counts[k],k))
    return ranked[:k] if k is not None else ranked[0]


@measure('Giờ bắt đầu khung giờ có nhiều đơn nhất.', ('orders.order_ts',),'count','argmax')
def hourly_peak(s,p,f=(),**kw):
    from datetime import datetime
    rows=orders(s,p,f)
    if any(r.get('order_ts') is None for r in rows): _missing('order_ts')
    return winner([dict(r,hour=datetime.fromisoformat(str(r['order_ts'])).hour) for r in rows],'hour')


@measure('Ngày có nhiều đơn nhất.', ('orders',),'date','argmax')
def busiest_day(s,p,f=(),**kw): return winner([dict(r,date=day(r['order_date'])) for r in orders(s,p,f)],'date')


@measure('Khách có nhiều ngày mua nhất.', ('orders',),'name','argmax')
def loyal_customer(s,p,f=(),**kw): return winner([dict(r,date=day(r['order_date'])) for r in orders(s,p,f) if r['customer']],'customer','date')


@measure('Khách có AOV cao nhất với ít nhất ba đơn.', ('orders','lines'),'name','argmax')
def big_spender(s,p,f=(),**kw):
    from .vector import fast
    counts = fast('order_count',s,p,f,group_by=['customer'])
    revenues = fast('revenue',s,p,f,group_by=['customer'])
    scores = {key[0]: divide(revenues.get(key,0),count) for key,count in counts.items() if count >= 3}
    if not scores: raise Unanswerable('Không khách nào có ít nhất ba đơn')
    return sorted(scores,key=lambda k:(-scores[k],k))[0]


@measure('Khách có nhiều đơn huỷ nhất.', ('orders',),'name','argmax')
def most_cancelling_customer(s,p,f=(),**kw): return winner([r for r in orders(s,p,f,True) if r['customer'] and r['status']=='cancelled'],'customer')


@measure('Bán chạy theo tổng lượng cơ bản, bỏ huỷ/trả và phí; hoà mã tăng.', ('lines',),'name','argmax')
def most_popular_item(s,p,f=(),k=None,**kw):
    rows=sales(s,p,f,True)
    total(rows,'qty_base')
    scores={}
    for row in rows:
        key=row.get('product')
        if key is not None: scores[key]=scores.get(key,0)+row['qty_base']
    if not scores: raise Unanswerable('Không có đối tượng phù hợp')
    ranked=sorted(scores,key=lambda key:(-scores[key],str(key)))
    return ranked[:k] if k is not None else ranked[0]


@measure('Nhân viên có nhiều ngày làm, mọi trạng thái đơn.', ('orders',),'name','argmax')
def hardest_working_staff(s,p,f=(),**kw):
    rows=[dict(r,staff=r.get('staff_id') or r.get('staff_name'),date=day(r['order_date'])) for r in orders(s,p,f,True)]
    return winner(rows,'staff','date')


@measure('Nhân viên doanh thu cao nhất.', ('orders','lines'),'name','argmax')
def staff_best_seller(s,p,f=(),**kw):
    scores={}
    for r in sales(s,p,f):
        key=r.get('staff_id') or r.get('staff_name')
        if key is not None: scores[key]=scores.get(key,0)+r['line_amount']
    if not scores: raise Unanswerable('Thiếu nhân viên')
    return sorted(scores,key=lambda k:(-scores[k],k))[0]


@measure('Truy cập bảng ngành có thật; lọc, nhóm và tổng hợp theo cột khai báo.', (), 'qty','sum')
def other_tables(s,p,f=(),table=None,field=None,date_field='date',aggregation='sum',**kw):
    if not isinstance(table, str) or not table.startswith(('other_', 'other:')):
        raise Unanswerable('Cần tên bảng other_*')
    if date_field is None:
        if p.kind != 'all_data': raise Unanswerable('Bảng không ngày không hỗ trợ lọc kỳ')
        rows = s.require(table)
    else: rows=s.dated(table,date_field,p)
    if aggregation=='count':
        from .conventions import explode
        return len(select(explode(rows,field) if field else rows, f))
    rows = select(rows,f)
    if field is None: raise Unanswerable('Cần cột số đo')
    if aggregation=='distinct': return len({r[field] for r in rows})
    if aggregation=='sum': return total(rows,field)
    if aggregation=='average': return divide(total(rows,field),len(rows))
    raise Unanswerable('Phép tổng hợp chưa định nghĩa')


@measure('Đếm từng việc/dịch vụ trong ô nhiều giá trị theo quy ước README; params.field là cột công việc, không chia tiền phiếu.', ('lines',),'count','count')
def service_count(s,p,f=(),field=None,**kw):
    from .conventions import explode
    if field is None: raise Unanswerable('Cần cột công việc')
    rows = s.lines(p)
    if not any(field in (r.get('convention_multi') or {}) for r in rows):
        raise Unanswerable('Thiếu quy ước công việc nhiều giá trị')
    return len(select(explode(rows,field),f))


@measure('Thành viên mới theo ngày đăng ký, kể cả chưa mua.', ('customers.registered_date',),'count','count')
def new_members(s,p,f=(),**kw): return len(select(s.dated('customers','registered_date',p),f))


@measure('Trung bình mỗi thứ trong kỳ, gồm ngày không bán.', ('orders','lines'),'money','average')
def weekday_average_revenue(s,p,f=(),weekday=None,**kw):
    # Count calendar occurrences, including dates with no sales, through as_of.
    p = replace(p, end=min(p.end, s.as_of), weekday=p.weekday if weekday is None else weekday)
    return divide(evaluate('revenue',s,p,f),p.days)


# Named semantic aliases share one implementation and retain independent catalog entries.
for _name,_source,_desc in [
    ('supplier_ranking_money','purchase_total','Nhà cung cấp xếp theo tiền nhập.'),
    ('supplier_ranking_receipts','purchase_count','Nhà cung cấp xếp theo số phiếu nhập.'),
    ('payment_method_revenue','revenue','Doanh thu theo hình thức trên đơn.'),
    ('channel_revenue','revenue','Doanh thu theo kênh trên đơn.'),
    ('customer_group_revenue','revenue','Doanh thu nhóm khách, vãng lai không thuộc nhóm.')]:
    _m=REGISTRY[_source]
    REGISTRY[_name]=Measure(_name,_desc,_m.required_capabilities,_m.output_kind,_m.default_aggregation,_m.function)
    globals()[_name]=_m.function


@measure('Tỉ trọng doanh thu hình thức thanh toán trên doanh thu cả shop.', ('orders','lines'),'percent','ratio')
def payment_method_share(s,p,f=(),**kw): return 100*divide(revenue(s,p,f),revenue(s,p))


@measure('Tỉ trọng doanh thu kênh trên doanh thu cả shop.', ('orders','lines'),'percent','ratio')
def channel_share(s,p,f=(),**kw): return payment_method_share(s,p,f)


@measure('Tỉ trọng doanh thu nhóm trên cả shop, gồm vãng lai.', ('orders','lines'),'percent','ratio')
def customer_group_share(s,p,f=(),**kw): return payment_method_share(s,p,f)
