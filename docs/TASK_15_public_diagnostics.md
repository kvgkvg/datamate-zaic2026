# TASK 15 public input diagnostics

These checks use inputs and canonical diagnostics only. Baseline parse counts include excluded export furniture. The table lists every affected source/column; no date or money format failure was found among the shown examples.

| Shop | Source | Column → field | Raw failures | Examples |
|---|---|---|---:|---|
| dev_014 | SoBanHang.xlsx::T1-2026 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: tiền tính bằng đồng |
| dev_014 | SoBanHang.xlsx::T10-2025 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T11-2025 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T12-2025 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T2-2026 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T3-2026 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: số liệu ghi tay, Ghi chú: tiền tính bằng đồng |
| dev_014 | SoBanHang.xlsx::T4-2026 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T5-2026 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: tiền tính bằng đồng |
| dev_014 | SoBanHang.xlsx::T6-2026 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T7-2025 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T7-2026 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T8-2025 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: tiền tính bằng đồng |
| dev_014 | SoBanHang.xlsx::T8-2026 | Ngày → order_date | 2 | Tổng cộng, Ghi chú: số liệu ghi tay |
| dev_014 | SoBanHang.xlsx::T9-2025 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: số liệu ghi tay, Ghi chú: tiền tính bằng đồng |
| dev_014 | SoBanHang.xlsx::T9-2026 | Ngày → order_date | 3 | Tổng cộng, Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T1-2026 | Ngày → order_date | 1 | Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T10-2025 | Ngày → order_date | 2 | Ghi chú: số liệu ghi tay, Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T11-2025 | Ngày → order_date | 1 | Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T12-2025 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T2-2026 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T3-2026 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T4-2026 | Ngày → order_date | 2 | Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T5-2026 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T6-2026 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T7-2025 | Ngày → order_date | 2 | Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T7-2026 | Ngày → order_date | 2 | Ghi chú: tiền tính bằng đồng, Ghi chú: số liệu ghi tay |
| dev_012 | SoSuaXe.xlsx::T8-2025 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T8-2026 | Ngày → order_date | 1 | Ghi chú: tiền tính bằng đồng |
| dev_012 | SoSuaXe.xlsx::T9-2025 | Ngày → order_date | 1 | Ghi chú: số liệu ghi tay |
| dev_002 | BanHang_T10_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 25 | Giá sản phẩm |
| dev_002 | BanHang_T10_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 25 | Ngày đặt hàng |
| dev_002 | BanHang_T10_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 25 | Số lượng sản phẩm |
| dev_002 | BanHang_T10_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 25 | Tổng tiền |
| dev_002 | BanHang_T11_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 27 | Giá sản phẩm |
| dev_002 | BanHang_T11_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 27 | Ngày đặt hàng |
| dev_002 | BanHang_T11_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 27 | Số lượng sản phẩm |
| dev_002 | BanHang_T11_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 27 | Tổng tiền |
| dev_002 | BanHang_T12_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 27 | Giá sản phẩm |
| dev_002 | BanHang_T12_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 27 | Ngày đặt hàng |
| dev_002 | BanHang_T12_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 27 | Số lượng sản phẩm |
| dev_002 | BanHang_T12_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 27 | Tổng tiền |
| dev_002 | BanHang_T1_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 22 | Giá sản phẩm |
| dev_002 | BanHang_T1_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 22 | Ngày đặt hàng |
| dev_002 | BanHang_T1_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 22 | Số lượng sản phẩm |
| dev_002 | BanHang_T1_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 22 | Tổng tiền |
| dev_002 | BanHang_T1_2026.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 24 | Giá sản phẩm |
| dev_002 | BanHang_T1_2026.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 24 | Ngày đặt hàng |
| dev_002 | BanHang_T1_2026.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 24 | Số lượng sản phẩm |
| dev_002 | BanHang_T1_2026.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 24 | Tổng tiền |
| dev_002 | BanHang_T2_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 23 | Giá sản phẩm |
| dev_002 | BanHang_T2_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 23 | Ngày đặt hàng |
| dev_002 | BanHang_T2_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 23 | Số lượng sản phẩm |
| dev_002 | BanHang_T2_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 23 | Tổng tiền |
| dev_002 | BanHang_T2_2026.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 16 | Giá sản phẩm |
| dev_002 | BanHang_T2_2026.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 16 | Ngày đặt hàng |
| dev_002 | BanHang_T2_2026.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 16 | Số lượng sản phẩm |
| dev_002 | BanHang_T2_2026.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 16 | Tổng tiền |
| dev_002 | BanHang_T3_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 29 | Giá sản phẩm |
| dev_002 | BanHang_T3_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 29 | Ngày đặt hàng |
| dev_002 | BanHang_T3_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 29 | Số lượng sản phẩm |
| dev_002 | BanHang_T3_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 29 | Tổng tiền |
| dev_002 | BanHang_T3_2026.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 25 | Giá sản phẩm |
| dev_002 | BanHang_T3_2026.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 25 | Ngày đặt hàng |
| dev_002 | BanHang_T3_2026.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 25 | Số lượng sản phẩm |
| dev_002 | BanHang_T3_2026.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 25 | Tổng tiền |
| dev_002 | BanHang_T4_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 26 | Giá sản phẩm |
| dev_002 | BanHang_T4_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 26 | Ngày đặt hàng |
| dev_002 | BanHang_T4_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 26 | Số lượng sản phẩm |
| dev_002 | BanHang_T4_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 26 | Tổng tiền |
| dev_002 | BanHang_T4_2026.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 23 | Giá sản phẩm |
| dev_002 | BanHang_T4_2026.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 23 | Ngày đặt hàng |
| dev_002 | BanHang_T4_2026.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 23 | Số lượng sản phẩm |
| dev_002 | BanHang_T4_2026.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 23 | Tổng tiền |
| dev_002 | BanHang_T5_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 31 | Giá sản phẩm |
| dev_002 | BanHang_T5_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 31 | Ngày đặt hàng |
| dev_002 | BanHang_T5_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 31 | Số lượng sản phẩm |
| dev_002 | BanHang_T5_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 31 | Tổng tiền |
| dev_002 | BanHang_T5_2026.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 18 | Giá sản phẩm |
| dev_002 | BanHang_T5_2026.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 18 | Ngày đặt hàng |
| dev_002 | BanHang_T5_2026.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 18 | Số lượng sản phẩm |
| dev_002 | BanHang_T5_2026.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 18 | Tổng tiền |
| dev_002 | BanHang_T6_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 24 | Giá sản phẩm |
| dev_002 | BanHang_T6_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 24 | Ngày đặt hàng |
| dev_002 | BanHang_T6_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 24 | Số lượng sản phẩm |
| dev_002 | BanHang_T6_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 24 | Tổng tiền |
| dev_002 | BanHang_T7_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 26 | Giá sản phẩm |
| dev_002 | BanHang_T7_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 26 | Ngày đặt hàng |
| dev_002 | BanHang_T7_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 26 | Số lượng sản phẩm |
| dev_002 | BanHang_T7_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 26 | Tổng tiền |
| dev_002 | BanHang_T8_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 27 | Giá sản phẩm |
| dev_002 | BanHang_T8_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 27 | Ngày đặt hàng |
| dev_002 | BanHang_T8_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 27 | Số lượng sản phẩm |
| dev_002 | BanHang_T8_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 27 | Tổng tiền |
| dev_002 | BanHang_T9_2025.xlsx::DonHang_ChiTiet | Giá sản phẩm → unit_price | 27 | Giá sản phẩm |
| dev_002 | BanHang_T9_2025.xlsx::DonHang_ChiTiet | Ngày đặt hàng → order_date | 27 | Ngày đặt hàng |
| dev_002 | BanHang_T9_2025.xlsx::DonHang_ChiTiet | Số lượng sản phẩm → qty | 27 | Số lượng sản phẩm |
| dev_002 | BanHang_T9_2025.xlsx::DonHang_ChiTiet | Tổng tiền → line_amount | 27 | Tổng tiền |

## Missing quantities and unit structure

- dev_012: order-only motorcycle service ledger. It records work descriptions, vehicle, mechanic and money, with no item quantities, units or conversion table. Its 100% missing qty_base is expected absence, not a failed conversion.
- dev_013: all missing quantities belong to non-goods voucher, points and shipping rows. The raw all-line ratio is 35.46%; ordinary goods quantities are present. The existing wildcard carton conversion is a profile simplification; no factor is guessed from item names.
- dev_004: name-keyed conversion master has base and large columns reversed in the old mapping. For example, brick units labeled viên get a ×1000 multiplier; cement bao gets ×20, while the large unit sits in parent_unit. PVC products have bó/cây packaging and recorded 4 m product descriptions. A description containing 4 m is not permission to convert cây to meters. Other item families include bao/tấn, viên/thiên, m3/xe, and m/cuộn. The generic repair reads explicitly documented large/base columns and preserves per-item factors.
- The same reversed conversion layout occurs on labeled biz_105 and biz_121. The same inappropriate order fill-down drops catalogs/purchases/lots on multiple train proxies. Decimal/grouping money regression is confirmed on train source cells and synthetic fixtures. These fixes are not inferred from public outcomes.
