"""Compact Vietnamese prompt catalog generated from the actual registry."""
from .measures import REGISTRY
from .period import PeriodSpec

DIMENSIONS = {
    'product':'mặt hàng', 'category':'nhóm hàng', 'customer':'khách định danh',
    'customer_group':'nhóm khách', 'staff_id':'nhân viên', 'supplier':'nhà cung cấp',
    'payment_method':'hình thức trên đơn', 'channel':'kênh bán', 'base_unit':'đơn vị cơ bản',
    'active_ingredient':'hoạt chất đúng chuỗi', 'brand':'hãng danh mục', 'size':'size danh mục',
    'day':'ngày', 'month':'tháng', 'week':'tuần bắt đầu thứ Hai', 'hour':'giờ 0–23',
}


def render_catalog(shop=None):
    lines=['SỐ ĐO (tên | nghĩa | kiểu | cần):']
    for name,m in REGISTRY.items():
        if shop is not None and any(cap.split('.')[0] not in shop.tables for cap in m.required_capabilities): continue
        lines.append(f'{name}|{m.description_vi}|{m.output_kind}|{",".join(m.required_capabilities)}')
    lines.append('CHIỀU: '+'; '.join(f'{k}={v}' for k,v in DIMENSIONS.items()))
    lines.append('KỲ: '+', '.join(PeriodSpec.model_fields['kind'].annotation.__args__))
    lines.append('Tuần thứ Hai; khoảng gồm hai đầu; weekday 0=Hai; as_of chặn tương lai. '
                 'So sánh diff, pct_change, ratio, share_of_total; gt/lt không gồm ngưỡng; ge/le có gồm. '
                 'unanswerable chỉ khi period_outside_data hoặc info_not_recorded được kiểm chứng; lỗi engine→abstain. '
                 '“nào ... nhất”→group_by + rank k=1; top N→rank k=N + list; '
                 '“trung bình mỗi đơn”→avg_order_value; “đóng góp % doanh thu”→revenue share_of_total. '
                 'busiest_day = ngày có NHIỀU ĐƠN nhất. '
                 '“ngày/tháng nào doanh thu cao nhất”→revenue, group_by day/month, rank desc k=1. '
                 'avg_order_value = trung bình mỗi đơn (doanh thu/số đơn). '
                 'weekday_average_revenue chỉ khi hỏi “trung bình mỗi thứ X”. '
                 'avg_purchase_price = giá nhập bình quân theo số lượng nhập. '
                 '“nhóm X”→category filter, không phải product_name. '
                 '“ca chiều so với ca sáng”→shift comparison, baseline morning. '
                 'compare_to kind=previous/same_period_last_year/before_tet/morning/price_increase (n,new_price); engine tính kỳ. '
                 'outputs [{measure,period,filters}] trả list số theo thứ tự; series {measure,unit,count,end,order} cho chuỗi kỳ. '
                 'stock_in_big_units trả [nguyên,lẻ cơ bản]. Thực thể mơ hồ→abstain; hoà theo mã tăng.')
    return '\n'.join(lines)


catalog = render_catalog
