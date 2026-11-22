"""Compact Vietnamese prompt catalog generated from the actual registry."""
from .measures import REGISTRY
from .period import PeriodSpec

DIMENSIONS = {
    'product':'mặt hàng', 'category':'nhóm hàng', 'customer':'khách định danh',
    'customer_group':'nhóm khách', 'staff_id':'nhân viên', 'supplier':'nhà cung cấp',
    'payment_method':'hình thức trên đơn', 'channel':'kênh bán', 'base_unit':'đơn vị cơ bản',
    'active_ingredient':'hoạt chất đúng chuỗi', 'brand':'hãng danh mục', 'size':'size danh mục',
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
                 'Thiếu dữ liệu→unanswerable; thực thể mơ hồ→abstain; hoà theo mã tăng.')
    return '\n'.join(lines)


catalog = render_catalog
