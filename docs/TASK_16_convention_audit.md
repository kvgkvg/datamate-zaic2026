# TASK 16 README convention inventory

Complete conservative extraction: every non-heading prose/column/rule line is retained, excluding bare file listings. Long lines can contain several sentences. Class labels are static evidence triage, never runtime rules. Status describes baseline capability, not proof of a correct answer. All 30 train READMEs precede the 14 public READMEs in the JSON; public is inputs only.

| Shop | README line | Convention | Baseline | Evidence |
|---|---:|---|---|---|
| biz_101 | 3 | column_mapping | mapped-or-extra | Một file phẳng, mỗi dòng một bản ghi (một dòng hàng trong đơn). |
| biz_101 | 9 | column_mapping | mapped-or-extra | - **Giá bán**: đơn giá |
| biz_101 | 10 | column_mapping | mapped-or-extra | - **Kết quả**: trạng thái đơn |
| biz_101 | 11 | column_mapping | mapped-or-extra | - **Nội dung**: tên hàng |
| biz_101 | 12 | column_mapping | mapped-or-extra | - **Ngày tháng**: ngày bán |
| biz_101 | 13 | units | implemented | - **Đơn vị (tính)**: đơn vị tính |
| biz_101 | 14 | column_mapping | mapped-or-extra | - **so_luong**: số lượng |
| biz_101 | 15 | column_mapping | mapped-or-extra | - **Thanh tien**: thành tiền sau giảm |
| biz_101 | 16 | units | implemented | - **Quy ra ĐV lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_101 | 17 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_101 | 18 | column_mapping | mapped-or-extra | - **Đối tác**: tên khách (Khách lẻ nếu không lưu) |
| biz_101 | 21 | dates | implemented | - Dữ liệu có đến hết 24/08/2026. |
| biz_101 | 22 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_101 | 23 | units | implemented | - Coca Cola 330ml: 1 lốc = 6 lon |
| biz_101 | 24 | units | implemented | - Coca Cola 330ml: 1 thùng = 24 lon |
| biz_101 | 25 | units | implemented | - Pepsi 330ml: 1 lốc = 6 lon |
| biz_101 | 26 | units | implemented | - Pepsi 330ml: 1 thùng = 24 lon |
| biz_101 | 27 | units | implemented | - Sting dâu 330ml: 1 lốc = 6 chai |
| biz_101 | 28 | units | implemented | - Sting dâu 330ml: 1 thùng = 24 chai |
| biz_101 | 29 | units | implemented | - Red Bull 250ml: 1 lốc = 6 lon |
| biz_101 | 30 | units | implemented | - Red Bull 250ml: 1 thùng = 24 lon |
| biz_101 | 31 | units | implemented | - Trà xanh 0 độ 455ml: 1 lốc = 6 chai |
| biz_101 | 32 | units | implemented | - Trà xanh 0 độ 455ml: 1 thùng = 24 chai |
| biz_101 | 33 | units | implemented | - Nước suối Aquafina 500ml: 1 lốc = 6 chai |
| biz_101 | 34 | units | implemented | - Nước suối Aquafina 500ml: 1 thùng = 24 chai |
| biz_101 | 35 | units | implemented | - Nước suối Lavie 1.5L: 1 lốc = 6 chai |
| biz_101 | 36 | units | implemented | - Nước suối Lavie 1.5L: 1 thùng = 12 chai |
| biz_101 | 37 | units | implemented | - Bia Tiger 330ml: 1 lốc = 6 lon |
| biz_101 | 38 | units | implemented | - Bia Tiger 330ml: 1 thùng = 24 lon |
| biz_101 | 39 | units | implemented | - Bia Sài Gòn Special 330ml: 1 lốc = 6 lon |
| biz_101 | 40 | units | implemented | - Bia Sài Gòn Special 330ml: 1 thùng = 24 lon |
| biz_101 | 41 | units | implemented | - Bia Heineken 330ml: 1 lốc = 6 lon |
| biz_101 | 42 | units | implemented | - Bia Heineken 330ml: 1 thùng = 24 lon |
| biz_101 | 43 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 lốc = 4 hộp |
| biz_101 | 44 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 thùng = 48 hộp |
| biz_101 | 45 | units | implemented | - Sữa TH true MILK 180ml: 1 lốc = 4 hộp |
| biz_101 | 46 | units | implemented | - Sữa TH true MILK 180ml: 1 thùng = 48 hộp |
| biz_101 | 47 | units | implemented | - Sữa đặc Ông Thọ 380g: 1 thùng = 48 hộp |
| biz_101 | 48 | units | implemented | - Sữa chua Vinamilk có đường: 1 lốc = 4 hộp |
| biz_101 | 49 | units | implemented | - Sữa chua Vinamilk có đường: 1 thùng = 48 hộp |
| biz_101 | 50 | units | implemented | - Yakult 65ml: 1 lốc = 5 chai |
| biz_101 | 51 | units | implemented | - Yakult 65ml: 1 thùng = 50 chai |
| biz_101 | 52 | units | implemented | - Mì Hảo Hảo tôm chua cay: 1 thùng = 30 gói |
| biz_101 | 53 | units | implemented | - Mì Omachi sườn hầm: 1 thùng = 30 gói |
| biz_101 | 54 | units | implemented | - Mì 3 Miền tôm hùm: 1 thùng = 30 gói |
| biz_101 | 55 | units | implemented | - Phở Vifon bò: 1 thùng = 30 gói |
| biz_101 | 56 | units | implemented | - Gạo ST25: 1 bao = 5 kg |
| biz_101 | 57 | units | implemented | - Gạo ST25: 1 bao 25kg = 25 kg |
| biz_101 | 58 | units | implemented | - Gạo thơm Jasmine: 1 bao = 5 kg |
| biz_101 | 59 | units | implemented | - Gạo thơm Jasmine: 1 bao 25kg = 25 kg |
| biz_101 | 60 | units | implemented | - Đường Biên Hòa 1kg: 1 thùng = 12 gói |
| biz_101 | 61 | units | implemented | - Muối I-ốt 500g: 1 thùng = 20 gói |
| biz_101 | 62 | units | implemented | - Bột ngọt Ajinomoto 400g: 1 thùng = 20 gói |
| biz_101 | 63 | units | implemented | - Hạt nêm Knorr 400g: 1 thùng = 20 gói |
| biz_101 | 64 | units | implemented | - Nước mắm Nam Ngư 750ml: 1 thùng = 12 chai |
| biz_101 | 65 | units | implemented | - Nước tương Maggi 700ml: 1 thùng = 12 chai |
| biz_101 | 66 | units | implemented | - Dầu ăn Tường An 1L: 1 thùng = 12 chai |
| biz_101 | 67 | units | implemented | - Dầu ăn Simply 2L: 1 thùng = 6 chai |
| biz_101 | 68 | units | implemented | - Tương ớt Chinsu 250g: 1 thùng = 24 chai |
| biz_101 | 69 | units | implemented | - Trứng gà so: 1 vỉ = 10 quả |
| biz_101 | 70 | units | implemented | - Trứng gà so: 1 hộp 30 = 30 quả |
| biz_101 | 71 | units | implemented | - Xúc xích Vissan 5 cây: 1 thùng = 20 gói |
| biz_101 | 72 | units | implemented | - Cá hộp 3 Cô Gái 155g: 1 lốc = 10 hộp |
| biz_101 | 73 | units | implemented | - Đậu phộng rang muối 200g: 1 thùng = 20 gói |
| biz_101 | 74 | units | implemented | - Snack Oishi tôm cay 40g: 1 thùng = 50 gói |
| biz_101 | 75 | units | implemented | - Snack Lay's vị tự nhiên 56g: 1 thùng = 32 gói |
| biz_101 | 76 | units | implemented | - Bánh Oreo 133g: 1 lốc = 12 gói |
| biz_101 | 77 | units | implemented | - Bánh Chocopie 12 cái: 1 thùng = 8 hộp |
| biz_101 | 78 | units | implemented | - Bánh quy Cosy 200g: 1 thùng = 20 gói |
| biz_101 | 79 | units | implemented | - Kẹo Alpenliebe 100g: 1 thùng = 40 gói |
| biz_101 | 80 | units | implemented | - Kẹo cao su Doublemint: 1 lốc = 20 vỉ |
| biz_101 | 81 | units | implemented | - Hạt hướng dương 200g: 1 thùng = 20 gói |
| biz_101 | 82 | units | implemented | - Bột giặt OMO 3kg: 1 thùng = 4 gói |
| biz_101 | 83 | units | implemented | - Nước giặt Ariel 3.2L: 1 thùng = 4 chai |
| biz_101 | 84 | units | implemented | - Nước rửa chén Sunlight 750g: 1 thùng = 12 chai |
| biz_101 | 85 | units | implemented | - Nước lau sàn Sunlight 1L: 1 thùng = 12 chai |
| biz_101 | 86 | units | implemented | - Kem đánh răng P/S 180g: 1 thùng = 36 hộp |
| biz_101 | 87 | units | implemented | - Bàn chải Colgate: 1 lốc = 12 cái |
| biz_101 | 88 | units | implemented | - Dầu gội Clear 630g: 1 thùng = 6 chai |
| biz_101 | 89 | units | implemented | - Sữa tắm Lifebuoy 850g: 1 thùng = 6 chai |
| biz_101 | 90 | units | implemented | - Xà bông Lifebuoy 90g: 1 lốc = 6 cục |
| biz_101 | 91 | units | implemented | - Xà bông Lifebuoy 90g: 1 thùng = 72 cục |
| biz_101 | 92 | units | implemented | - Giấy vệ sinh Pulppy 10 cuộn: 1 thùng = 6 lốc |
| biz_101 | 93 | units | implemented | - Khăn giấy Tempo 10 gói: 1 thùng = 12 lốc |
| biz_101 | 94 | units | implemented | - Băng vệ sinh Diana 8 miếng: 1 thùng = 48 gói |
| biz_101 | 95 | units | implemented | - Tã Bobby M 32 miếng: 1 thùng = 4 gói |
| biz_101 | 96 | units | implemented | - Thuốc lá Vinataba: 1 cây = 10 gói |
| biz_101 | 97 | units | implemented | - Thuốc lá Jet: 1 cây = 10 gói |
| biz_101 | 98 | units | implemented | - Pin Panasonic AA: 1 hộp = 12 vỉ |
| biz_101 | 99 | units | implemented | - Nhang Quảng Trí bó: 1 thùng = 20 bó |
| biz_102 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_102 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_102 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_102 | 5 | dates | implemented | File `DonHang_ChiTiet.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_102 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_102 | 13 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_102 | 14 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_102 | 15 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_102 | 16 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_102 | 17 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_102 | 18 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_102 | 19 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_102 | 20 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_102 | 23 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_102 | 24 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_102 | 25 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_102 | 26 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_102 | 29 | dates | implemented | - Dữ liệu có đến hết 16/06/2026. |
| biz_102 | 30 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`. |
| biz_103 | 3 | column_mapping | mapped-or-extra | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm. |
| biz_103 | 5 | dates | implemented | File `DonHang_ChiTiet.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_103 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_103 | 13 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_103 | 14 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_103 | 15 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_103 | 16 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_103 | 17 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_103 | 18 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_103 | 19 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_103 | 20 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_103 | 23 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_103 | 24 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_103 | 25 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_103 | 26 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_103 | 29 | dates | implemented | - Dữ liệu có đến hết 09/07/2026. |
| biz_103 | 30 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`. |
| biz_104 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_104 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_104 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…). File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| biz_104 | 10 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_104 | 11 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_104 | 12 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_104 | 13 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_104 | 14 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_104 | 15 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_104 | 16 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_104 | 17 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_104 | 18 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_104 | 21 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_104 | 22 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_104 | 23 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_104 | 24 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_104 | 27 | dates | implemented | - Dữ liệu có đến hết 02/06/2026. |
| biz_104 | 28 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`. |
| biz_105 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet. |
| biz_105 | 14 | column_mapping | mapped-or-extra | - **Hàng**: tên hàng |
| biz_105 | 15 | column_mapping | mapped-or-extra | - **so_luong**: số lượng |
| biz_105 | 16 | units | implemented | - **Unit**: đơn vị tính |
| biz_105 | 17 | column_mapping | mapped-or-extra | - **Trị giá**: thành tiền sau giảm |
| biz_105 | 18 | column_mapping | mapped-or-extra | - **Status**: trạng thái đơn |
| biz_105 | 19 | column_mapping | mapped-or-extra | - **Giá lẻ**: đơn giá |
| biz_105 | 20 | row_kinds | partial | - **Giờ**: giờ đặt đơn (dòng trả hàng: lúc trả) |
| biz_105 | 21 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_105 | 22 | column_mapping | mapped-or-extra | - **Ngày giao dịch**: ngày bán |
| biz_105 | 23 | column_mapping | mapped-or-extra | - **Khách**: tên khách (Khách lẻ nếu không lưu) |
| biz_105 | 26 | column_mapping | mapped-or-extra | - **Hàng**: tên hàng |
| biz_105 | 27 | column_mapping | mapped-or-extra | - **so_luong**: số lượng |
| biz_105 | 28 | units | implemented | - **Unit**: đơn vị tính |
| biz_105 | 29 | column_mapping | mapped-or-extra | - **Trị giá**: thành tiền sau giảm |
| biz_105 | 30 | column_mapping | mapped-or-extra | - **Status**: trạng thái đơn |
| biz_105 | 31 | column_mapping | mapped-or-extra | - **Giá lẻ**: đơn giá |
| biz_105 | 32 | row_kinds | partial | - **Giờ**: giờ đặt đơn (dòng trả hàng: lúc trả) |
| biz_105 | 33 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_105 | 34 | column_mapping | mapped-or-extra | - **Ngày giao dịch**: ngày bán |
| biz_105 | 35 | column_mapping | mapped-or-extra | - **Khách**: tên khách (Khách lẻ nếu không lưu) |
| biz_105 | 38 | units | implemented | - **Tên món**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_105 | 39 | units | implemented | - **Đơn vị gốc**: đơn vị cơ bản |
| biz_105 | 40 | units | implemented | - **ĐV nhập**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_105 | 41 | units | implemented | - **Hệ số**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_105 | 44 | column_mapping | mapped-or-extra | - **Hàng hóa**: tên hàng |
| biz_105 | 45 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_105 | 46 | units | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| biz_105 | 46 | dates | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| biz_105 | 49 | column_mapping | mapped-or-extra | - **Số phiếu**: mã phiếu nhập |
| biz_105 | 50 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| biz_105 | 51 | column_mapping | mapped-or-extra | - **Ghi chu**: ghi chú |
| biz_105 | 52 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| biz_105 | 53 | column_mapping | mapped-or-extra | - **Nhà cung cấp**: nhà cung cấp |
| biz_105 | 54 | column_mapping | mapped-or-extra | - **Tên mặt hàng**: tên hàng |
| biz_105 | 55 | units | implemented | - **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_105 | 56 | units | implemented | - **ĐVT**: đơn vị nhập |
| biz_105 | 57 | column_mapping | mapped-or-extra | - **SL nhập**: số lượng nhập |
| biz_105 | 60 | column_mapping | mapped-or-extra | - **Ngày áp dụng**: ngày bắt đầu áp dụng giá |
| biz_105 | 61 | column_mapping | mapped-or-extra | - **ten_hang**: tên hàng |
| biz_105 | 62 | units | implemented | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| biz_105 | 62 | ledger_semantics | partial | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| biz_105 | 63 | column_mapping | mapped-or-extra | - **Giá cũ**: giá trước lần đổi (trống ở dòng đầu mỗi mặt hàng) |
| biz_105 | 66 | dates | implemented | - Dữ liệu có đến hết 24/06/2026. |
| biz_105 | 67 | row_kinds | implemented | - **Trả hàng**: hàng trả ghi số lượng âm, cùng mã đơn với đơn đã bán: đơn có dòng số lượng âm là đơn có trả hàng. |
| biz_105 | 68 | units | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_105 | 68 | dates | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_105 | 69 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| biz_105 | 70 | units | implemented | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_105 | 70 | ledger_semantics | partial | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_105 | 71 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhMuc.xlsx`. |
| biz_106 | 3 | column_mapping | mapped-or-extra | File máy POS xuất ra. |
| biz_106 | 18 | dates | implemented | - Dữ liệu có đến hết 14/09/2026. |
| biz_106 | 19 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng sau giảm giá** là số khách phải trả cho cả đơn. |
| biz_106 | 19 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng sau giảm giá** là số khách phải trả cho cả đơn. |
| biz_106 | 20 | units | implemented | - **Giá vốn**: **Giá vốn** là giá vốn một đơn vị bán. |
| biz_106 | 21 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_106 | 21 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_106 | 22 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_106 | 22 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_106 | 23 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachDonViTinh.xlsx`. |
| biz_107 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng chủ tiệm tự ghi trên Excel, một sheet: mỗi dòng một mặt hàng khách mua, không ghi mã đơn, không ghi tên khách. |
| biz_107 | 9 | column_mapping | mapped-or-extra | - **Trạng thái xử lý**: trạng thái đơn |
| biz_107 | 10 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_107 | 11 | column_mapping | mapped-or-extra | - **ngay_ban**: ngày bán |
| biz_107 | 12 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_107 | 13 | column_mapping | mapped-or-extra | - **Nội dung**: tên hàng |
| biz_107 | 14 | column_mapping | mapped-or-extra | - **don_gia**: đơn giá |
| biz_107 | 15 | units | implemented | - **Đơn vị (tính)**: đơn vị tính |
| biz_107 | 16 | units | implemented | - **Số lượng lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_107 | 19 | dates | implemented | - Dữ liệu có đến hết 22/07/2026. |
| biz_107 | 20 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_107 | 21 | units | implemented | - Coca Cola 330ml: 1 lốc = 6 lon |
| biz_107 | 22 | units | implemented | - Coca Cola 330ml: 1 thùng = 24 lon |
| biz_107 | 23 | units | implemented | - Pepsi 330ml: 1 lốc = 6 lon |
| biz_107 | 24 | units | implemented | - Pepsi 330ml: 1 thùng = 24 lon |
| biz_107 | 25 | units | implemented | - Sting dâu 330ml: 1 lốc = 6 chai |
| biz_107 | 26 | units | implemented | - Sting dâu 330ml: 1 thùng = 24 chai |
| biz_107 | 27 | units | implemented | - Red Bull 250ml: 1 lốc = 6 lon |
| biz_107 | 28 | units | implemented | - Red Bull 250ml: 1 thùng = 24 lon |
| biz_107 | 29 | units | implemented | - Trà xanh 0 độ 455ml: 1 lốc = 6 chai |
| biz_107 | 30 | units | implemented | - Trà xanh 0 độ 455ml: 1 thùng = 24 chai |
| biz_107 | 31 | units | implemented | - Nước suối Aquafina 500ml: 1 lốc = 6 chai |
| biz_107 | 32 | units | implemented | - Nước suối Aquafina 500ml: 1 thùng = 24 chai |
| biz_107 | 33 | units | implemented | - Nước suối Lavie 1.5L: 1 lốc = 6 chai |
| biz_107 | 34 | units | implemented | - Nước suối Lavie 1.5L: 1 thùng = 12 chai |
| biz_107 | 35 | units | implemented | - Bia Tiger 330ml: 1 lốc = 6 lon |
| biz_107 | 36 | units | implemented | - Bia Tiger 330ml: 1 thùng = 24 lon |
| biz_107 | 37 | units | implemented | - Bia Sài Gòn Special 330ml: 1 lốc = 6 lon |
| biz_107 | 38 | units | implemented | - Bia Sài Gòn Special 330ml: 1 thùng = 24 lon |
| biz_107 | 39 | units | implemented | - Bia Heineken 330ml: 1 lốc = 6 lon |
| biz_107 | 40 | units | implemented | - Bia Heineken 330ml: 1 thùng = 24 lon |
| biz_107 | 41 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 lốc = 4 hộp |
| biz_107 | 42 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 thùng = 48 hộp |
| biz_107 | 43 | units | implemented | - Sữa TH true MILK 180ml: 1 lốc = 4 hộp |
| biz_107 | 44 | units | implemented | - Sữa TH true MILK 180ml: 1 thùng = 48 hộp |
| biz_107 | 45 | units | implemented | - Sữa đặc Ông Thọ 380g: 1 thùng = 48 hộp |
| biz_107 | 46 | units | implemented | - Sữa chua Vinamilk có đường: 1 lốc = 4 hộp |
| biz_107 | 47 | units | implemented | - Sữa chua Vinamilk có đường: 1 thùng = 48 hộp |
| biz_107 | 48 | units | implemented | - Yakult 65ml: 1 lốc = 5 chai |
| biz_107 | 49 | units | implemented | - Yakult 65ml: 1 thùng = 50 chai |
| biz_107 | 50 | units | implemented | - Mì Hảo Hảo tôm chua cay: 1 thùng = 30 gói |
| biz_107 | 51 | units | implemented | - Mì Omachi sườn hầm: 1 thùng = 30 gói |
| biz_107 | 52 | units | implemented | - Mì 3 Miền tôm hùm: 1 thùng = 30 gói |
| biz_107 | 53 | units | implemented | - Phở Vifon bò: 1 thùng = 30 gói |
| biz_107 | 54 | units | implemented | - Gạo ST25: 1 bao = 5 kg |
| biz_107 | 55 | units | implemented | - Gạo ST25: 1 bao 25kg = 25 kg |
| biz_107 | 56 | units | implemented | - Gạo thơm Jasmine: 1 bao = 5 kg |
| biz_107 | 57 | units | implemented | - Gạo thơm Jasmine: 1 bao 25kg = 25 kg |
| biz_107 | 58 | units | implemented | - Đường Biên Hòa 1kg: 1 thùng = 12 gói |
| biz_107 | 59 | units | implemented | - Muối I-ốt 500g: 1 thùng = 20 gói |
| biz_107 | 60 | units | implemented | - Bột ngọt Ajinomoto 400g: 1 thùng = 20 gói |
| biz_107 | 61 | units | implemented | - Hạt nêm Knorr 400g: 1 thùng = 20 gói |
| biz_107 | 62 | units | implemented | - Nước mắm Nam Ngư 750ml: 1 thùng = 12 chai |
| biz_107 | 63 | units | implemented | - Nước tương Maggi 700ml: 1 thùng = 12 chai |
| biz_107 | 64 | units | implemented | - Dầu ăn Tường An 1L: 1 thùng = 12 chai |
| biz_107 | 65 | units | implemented | - Dầu ăn Simply 2L: 1 thùng = 6 chai |
| biz_107 | 66 | units | implemented | - Tương ớt Chinsu 250g: 1 thùng = 24 chai |
| biz_107 | 67 | units | implemented | - Trứng gà so: 1 vỉ = 10 quả |
| biz_107 | 68 | units | implemented | - Trứng gà so: 1 hộp 30 = 30 quả |
| biz_107 | 69 | units | implemented | - Xúc xích Vissan 5 cây: 1 thùng = 20 gói |
| biz_107 | 70 | units | implemented | - Cá hộp 3 Cô Gái 155g: 1 lốc = 10 hộp |
| biz_107 | 71 | units | implemented | - Đậu phộng rang muối 200g: 1 thùng = 20 gói |
| biz_107 | 72 | units | implemented | - Snack Oishi tôm cay 40g: 1 thùng = 50 gói |
| biz_107 | 73 | units | implemented | - Snack Lay's vị tự nhiên 56g: 1 thùng = 32 gói |
| biz_107 | 74 | units | implemented | - Bánh Oreo 133g: 1 lốc = 12 gói |
| biz_107 | 75 | units | implemented | - Bánh Chocopie 12 cái: 1 thùng = 8 hộp |
| biz_107 | 76 | units | implemented | - Bánh quy Cosy 200g: 1 thùng = 20 gói |
| biz_107 | 77 | units | implemented | - Kẹo Alpenliebe 100g: 1 thùng = 40 gói |
| biz_107 | 78 | units | implemented | - Kẹo cao su Doublemint: 1 lốc = 20 vỉ |
| biz_107 | 79 | units | implemented | - Hạt hướng dương 200g: 1 thùng = 20 gói |
| biz_107 | 80 | units | implemented | - Bột giặt OMO 3kg: 1 thùng = 4 gói |
| biz_107 | 81 | units | implemented | - Nước giặt Ariel 3.2L: 1 thùng = 4 chai |
| biz_107 | 82 | units | implemented | - Nước rửa chén Sunlight 750g: 1 thùng = 12 chai |
| biz_107 | 83 | units | implemented | - Nước lau sàn Sunlight 1L: 1 thùng = 12 chai |
| biz_107 | 84 | units | implemented | - Kem đánh răng P/S 180g: 1 thùng = 36 hộp |
| biz_107 | 85 | units | implemented | - Bàn chải Colgate: 1 lốc = 12 cái |
| biz_107 | 86 | units | implemented | - Dầu gội Clear 630g: 1 thùng = 6 chai |
| biz_107 | 87 | units | implemented | - Sữa tắm Lifebuoy 850g: 1 thùng = 6 chai |
| biz_107 | 88 | units | implemented | - Xà bông Lifebuoy 90g: 1 lốc = 6 cục |
| biz_107 | 89 | units | implemented | - Xà bông Lifebuoy 90g: 1 thùng = 72 cục |
| biz_107 | 90 | units | implemented | - Giấy vệ sinh Pulppy 10 cuộn: 1 thùng = 6 lốc |
| biz_107 | 91 | units | implemented | - Khăn giấy Tempo 10 gói: 1 thùng = 12 lốc |
| biz_107 | 92 | units | implemented | - Băng vệ sinh Diana 8 miếng: 1 thùng = 48 gói |
| biz_107 | 93 | units | implemented | - Tã Bobby M 32 miếng: 1 thùng = 4 gói |
| biz_107 | 94 | units | implemented | - Thuốc lá Vinataba: 1 cây = 10 gói |
| biz_107 | 95 | units | implemented | - Thuốc lá Jet: 1 cây = 10 gói |
| biz_107 | 96 | units | implemented | - Pin Panasonic AA: 1 hộp = 12 vỉ |
| biz_107 | 97 | units | implemented | - Nhang Quảng Trí bó: 1 thùng = 20 bó |
| biz_108 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_108 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_108 | 15 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_108 | 16 | column_mapping | mapped-or-extra | - **Thời gian**: ngày bán |
| biz_108 | 17 | column_mapping | mapped-or-extra | - **Mã KH**: mã khách (trống nếu khách lẻ) |
| biz_108 | 18 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_108 | 19 | column_mapping | mapped-or-extra | - **Tổng tiền hàng**: tổng tiền hàng của đơn (cộng thành tiền các dòng), trước giảm giá của đơn |
| biz_108 | 20 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_108 | 21 | column_mapping | mapped-or-extra | - **Khách đã trả**: đã thanh toán |
| biz_108 | 22 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_108 | 23 | column_mapping | mapped-or-extra | - **Thời gian tạo**: thời điểm đặt đơn (ngày giờ) |
| biz_108 | 24 | grain | implemented | - **Tổng sau giảm giá**: tổng tiền đơn |
| biz_108 | 25 | ledger_semantics | partial | - **Còn nợ**: còn nợ |
| biz_108 | 26 | column_mapping | mapped-or-extra | - **Kênh bán**: kênh bán |
| biz_108 | 27 | column_mapping | mapped-or-extra | - **Người bán**: mã nhân viên bán |
| biz_108 | 28 | column_mapping | mapped-or-extra | - **Trạng thái HĐĐT**: cột trống, không có dữ liệu |
| biz_108 | 31 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_108 | 32 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_108 | 33 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_108 | 34 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_108 | 35 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_108 | 36 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_108 | 37 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_108 | 38 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_108 | 39 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_108 | 40 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong đơn |
| biz_108 | 43 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_108 | 44 | column_mapping | mapped-or-extra | - **Tên hàng**: tên |
| biz_108 | 45 | column_mapping | mapped-or-extra | - **Nhóm hàng(3 Cấp)**: nhóm hàng |
| biz_108 | 46 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| biz_108 | 47 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_108 | 50 | column_mapping | mapped-or-extra | - **Mã khách hàng**: mã khách |
| biz_108 | 51 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên |
| biz_108 | 52 | column_mapping | mapped-or-extra | - **Điện thoại**: số điện thoại |
| biz_108 | 53 | column_mapping | mapped-or-extra | - **Nhóm khách hàng**: nhóm khách |
| biz_108 | 54 | column_mapping | mapped-or-extra | - **Địa chỉ**: địa chỉ |
| biz_108 | 55 | column_mapping | mapped-or-extra | - **Giới tính**: cột trống, không có dữ liệu |
| biz_108 | 56 | column_mapping | mapped-or-extra | - **Ngày tạo**: ngày tạo khách trên phần mềm |
| biz_108 | 59 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_108 | 60 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_108 | 61 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_108 | 62 | units | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_108 | 62 | dates | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_108 | 65 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_108 | 66 | column_mapping | mapped-or-extra | - **Thời gian**: ngày nhập |
| biz_108 | 67 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| biz_108 | 68 | column_mapping | mapped-or-extra | - **Cần trả NCC**: tổng tiền phiếu nhập |
| biz_108 | 69 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái phiếu nhập |
| biz_108 | 70 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| biz_108 | 73 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_108 | 74 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| biz_108 | 75 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_108 | 76 | units | implemented | - **ĐVT**: đơn vị tính |
| biz_108 | 77 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_108 | 78 | units | implemented | - **Đơn giá**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_108 | 81 | dates | implemented | - Dữ liệu có đến hết 29/05/2026. |
| biz_108 | 82 | dates | implemented | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_108 | 82 | ledger_semantics | partial | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_108 | 83 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_108 | 83 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_108 | 84 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_108 | 84 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_108 | 85 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_108 | 86 | units | implemented | - Coca Cola 330ml: 1 lốc = 6 lon |
| biz_108 | 87 | units | implemented | - Coca Cola 330ml: 1 thùng = 24 lon |
| biz_108 | 88 | units | implemented | - Pepsi 330ml: 1 lốc = 6 lon |
| biz_108 | 89 | units | implemented | - Pepsi 330ml: 1 thùng = 24 lon |
| biz_108 | 90 | units | implemented | - Sting dâu 330ml: 1 lốc = 6 chai |
| biz_108 | 91 | units | implemented | - Sting dâu 330ml: 1 thùng = 24 chai |
| biz_108 | 92 | units | implemented | - Red Bull 250ml: 1 lốc = 6 lon |
| biz_108 | 93 | units | implemented | - Red Bull 250ml: 1 thùng = 24 lon |
| biz_108 | 94 | units | implemented | - Trà xanh 0 độ 455ml: 1 lốc = 6 chai |
| biz_108 | 95 | units | implemented | - Trà xanh 0 độ 455ml: 1 thùng = 24 chai |
| biz_108 | 96 | units | implemented | - Nước suối Aquafina 500ml: 1 lốc = 6 chai |
| biz_108 | 97 | units | implemented | - Nước suối Aquafina 500ml: 1 thùng = 24 chai |
| biz_108 | 98 | units | implemented | - Nước suối Lavie 1.5L: 1 lốc = 6 chai |
| biz_108 | 99 | units | implemented | - Nước suối Lavie 1.5L: 1 thùng = 12 chai |
| biz_108 | 100 | units | implemented | - Bia Tiger 330ml: 1 lốc = 6 lon |
| biz_108 | 101 | units | implemented | - Bia Tiger 330ml: 1 thùng = 24 lon |
| biz_108 | 102 | units | implemented | - Bia Sài Gòn Special 330ml: 1 lốc = 6 lon |
| biz_108 | 103 | units | implemented | - Bia Sài Gòn Special 330ml: 1 thùng = 24 lon |
| biz_108 | 104 | units | implemented | - Bia Heineken 330ml: 1 lốc = 6 lon |
| biz_108 | 105 | units | implemented | - Bia Heineken 330ml: 1 thùng = 24 lon |
| biz_108 | 106 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 lốc = 4 hộp |
| biz_108 | 107 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 thùng = 48 hộp |
| biz_108 | 108 | units | implemented | - Sữa TH true MILK 180ml: 1 lốc = 4 hộp |
| biz_108 | 109 | units | implemented | - Sữa TH true MILK 180ml: 1 thùng = 48 hộp |
| biz_108 | 110 | units | implemented | - Sữa đặc Ông Thọ 380g: 1 thùng = 48 hộp |
| biz_108 | 111 | units | implemented | - Sữa chua Vinamilk có đường: 1 lốc = 4 hộp |
| biz_108 | 112 | units | implemented | - Sữa chua Vinamilk có đường: 1 thùng = 48 hộp |
| biz_108 | 113 | units | implemented | - Yakult 65ml: 1 lốc = 5 chai |
| biz_108 | 114 | units | implemented | - Yakult 65ml: 1 thùng = 50 chai |
| biz_108 | 115 | units | implemented | - Mì Hảo Hảo tôm chua cay: 1 thùng = 30 gói |
| biz_108 | 116 | units | implemented | - Mì Omachi sườn hầm: 1 thùng = 30 gói |
| biz_108 | 117 | units | implemented | - Mì 3 Miền tôm hùm: 1 thùng = 30 gói |
| biz_108 | 118 | units | implemented | - Phở Vifon bò: 1 thùng = 30 gói |
| biz_108 | 119 | units | implemented | - Gạo ST25: 1 bao = 5 kg |
| biz_108 | 120 | units | implemented | - Gạo ST25: 1 bao 25kg = 25 kg |
| biz_108 | 121 | units | implemented | - Gạo thơm Jasmine: 1 bao = 5 kg |
| biz_108 | 122 | units | implemented | - Gạo thơm Jasmine: 1 bao 25kg = 25 kg |
| biz_108 | 123 | units | implemented | - Đường Biên Hòa 1kg: 1 thùng = 12 gói |
| biz_108 | 124 | units | implemented | - Muối I-ốt 500g: 1 thùng = 20 gói |
| biz_108 | 125 | units | implemented | - Bột ngọt Ajinomoto 400g: 1 thùng = 20 gói |
| biz_108 | 126 | units | implemented | - Hạt nêm Knorr 400g: 1 thùng = 20 gói |
| biz_108 | 127 | units | implemented | - Nước mắm Nam Ngư 750ml: 1 thùng = 12 chai |
| biz_108 | 128 | units | implemented | - Nước tương Maggi 700ml: 1 thùng = 12 chai |
| biz_108 | 129 | units | implemented | - Dầu ăn Tường An 1L: 1 thùng = 12 chai |
| biz_108 | 130 | units | implemented | - Dầu ăn Simply 2L: 1 thùng = 6 chai |
| biz_108 | 131 | units | implemented | - Tương ớt Chinsu 250g: 1 thùng = 24 chai |
| biz_108 | 132 | units | implemented | - Trứng gà so: 1 vỉ = 10 quả |
| biz_108 | 133 | units | implemented | - Trứng gà so: 1 hộp 30 = 30 quả |
| biz_108 | 134 | units | implemented | - Xúc xích Vissan 5 cây: 1 thùng = 20 gói |
| biz_108 | 135 | units | implemented | - Cá hộp 3 Cô Gái 155g: 1 lốc = 10 hộp |
| biz_108 | 136 | units | implemented | - Đậu phộng rang muối 200g: 1 thùng = 20 gói |
| biz_108 | 137 | units | implemented | - Snack Oishi tôm cay 40g: 1 thùng = 50 gói |
| biz_108 | 138 | units | implemented | - Snack Lay's vị tự nhiên 56g: 1 thùng = 32 gói |
| biz_108 | 139 | units | implemented | - Bánh Oreo 133g: 1 lốc = 12 gói |
| biz_108 | 140 | units | implemented | - Bánh Chocopie 12 cái: 1 thùng = 8 hộp |
| biz_108 | 141 | units | implemented | - Bánh quy Cosy 200g: 1 thùng = 20 gói |
| biz_108 | 142 | units | implemented | - Kẹo Alpenliebe 100g: 1 thùng = 40 gói |
| biz_108 | 143 | units | implemented | - Kẹo cao su Doublemint: 1 lốc = 20 vỉ |
| biz_108 | 144 | units | implemented | - Hạt hướng dương 200g: 1 thùng = 20 gói |
| biz_108 | 145 | units | implemented | - Bột giặt OMO 3kg: 1 thùng = 4 gói |
| biz_108 | 146 | units | implemented | - Nước giặt Ariel 3.2L: 1 thùng = 4 chai |
| biz_108 | 147 | units | implemented | - Nước rửa chén Sunlight 750g: 1 thùng = 12 chai |
| biz_108 | 148 | units | implemented | - Nước lau sàn Sunlight 1L: 1 thùng = 12 chai |
| biz_108 | 149 | units | implemented | - Kem đánh răng P/S 180g: 1 thùng = 36 hộp |
| biz_108 | 150 | units | implemented | - Bàn chải Colgate: 1 lốc = 12 cái |
| biz_108 | 151 | units | implemented | - Dầu gội Clear 630g: 1 thùng = 6 chai |
| biz_108 | 152 | units | implemented | - Sữa tắm Lifebuoy 850g: 1 thùng = 6 chai |
| biz_108 | 153 | units | implemented | - Xà bông Lifebuoy 90g: 1 lốc = 6 cục |
| biz_108 | 154 | units | implemented | - Xà bông Lifebuoy 90g: 1 thùng = 72 cục |
| biz_108 | 155 | units | implemented | - Giấy vệ sinh Pulppy 10 cuộn: 1 thùng = 6 lốc |
| biz_108 | 156 | units | implemented | - Khăn giấy Tempo 10 gói: 1 thùng = 12 lốc |
| biz_108 | 157 | units | implemented | - Băng vệ sinh Diana 8 miếng: 1 thùng = 48 gói |
| biz_108 | 158 | units | implemented | - Tã Bobby M 32 miếng: 1 thùng = 4 gói |
| biz_108 | 159 | units | implemented | - Thuốc lá Vinataba: 1 cây = 10 gói |
| biz_108 | 160 | units | implemented | - Thuốc lá Jet: 1 cây = 10 gói |
| biz_108 | 161 | units | implemented | - Pin Panasonic AA: 1 hộp = 12 vỉ |
| biz_108 | 162 | units | implemented | - Nhang Quảng Trí bó: 1 thùng = 20 bó |
| biz_109 | 3 | column_mapping | mapped-or-extra | File máy POS xuất ra. |
| biz_109 | 5 | column_mapping | mapped-or-extra | Các danh sách `DanhSachHoaDon`, `DanhSachSanPham`, `DanhSachKhachHang`, `BaoCaoTonKho`, `DanhSachNhapHang`, `DanhSachChiTietNhapHang`, `SoQuy`, `DanhSachDonViTinh` nằm chung file `DuLieuBanHang.xlsx`, mỗi danh sách một sheet. |
| biz_109 | 12 | dates | implemented | - Dữ liệu có đến hết 05/08/2026. |
| biz_109 | 13 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng sau giảm giá** là số khách phải trả cho cả đơn. |
| biz_109 | 13 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng sau giảm giá** là số khách phải trả cho cả đơn. |
| biz_109 | 14 | units | implemented | - **Giá vốn**: **Giá vốn** là giá vốn một đơn vị bán. |
| biz_109 | 15 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_109 | 15 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_109 | 16 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_109 | 16 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_109 | 17 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DuLieuBanHang.xlsx`. |
| biz_110 | 3 | grain | partial | Danh sách hoá đơn, một file CSV: mỗi dòng một đơn hàng (hoá đơn), không có chi tiết mặt hàng trong đơn. |
| biz_110 | 9 | column_mapping | mapped-or-extra | - **Tien hang**: tiền hàng của đơn: cộng thành tiền các mặt hàng, trước giảm giá của đơn, chưa gồm phí giao |
| biz_110 | 10 | grain | implemented | - **TongTien**: số khách phải trả cho cả đơn (đã tính giảm giá của đơn và phí giao) |
| biz_110 | 11 | column_mapping | mapped-or-extra | - **Mã bill**: mã đơn |
| biz_110 | 12 | column_mapping | mapped-or-extra | - **Bên mua**: tên khách (Khách lẻ nếu không lưu) |
| biz_110 | 13 | column_mapping | mapped-or-extra | - **Ngày giao dịch**: ngày bán |
| biz_110 | 14 | column_mapping | mapped-or-extra | - **Status**: trạng thái đơn |
| biz_110 | 15 | column_mapping | mapped-or-extra | - **Da tra**: đã thanh toán |
| biz_110 | 16 | ledger_semantics | partial | - **Chưa trả**: số khách còn nợ của đơn (đơn huỷ: 0) |
| biz_110 | 19 | dates | implemented | - Dữ liệu có đến hết 03/07/2026. |
| biz_110 | 20 | dates | implemented | - **Còn nợ**: **Chưa trả** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_110 | 20 | ledger_semantics | partial | - **Còn nợ**: **Chưa trả** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_111 | 3 | name_joins | implemented | Dữ liệu bán hàng của tiệm, gồm vài file nối với nhau qua mã. |
| biz_111 | 13 | column_mapping | mapped-or-extra | - **Số KH**: mã khách (trống nếu khách lẻ) |
| biz_111 | 14 | column_mapping | mapped-or-extra | - **Xử lý**: trạng thái đơn |
| biz_111 | 15 | column_mapping | mapped-or-extra | - **NgayBan**: ngày bán |
| biz_111 | 16 | column_mapping | mapped-or-extra | - **Bán qua**: kênh bán |
| biz_111 | 17 | ledger_semantics | partial | - **Còn lại**: còn nợ |
| biz_111 | 18 | column_mapping | mapped-or-extra | - **Khách trả**: đã thanh toán |
| biz_111 | 19 | grain | implemented | - **Tổng bill**: tổng tiền đơn |
| biz_111 | 20 | column_mapping | mapped-or-extra | - **Phương thức TT**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| biz_111 | 21 | column_mapping | mapped-or-extra | - **Mã chứng từ**: mã đơn |
| biz_111 | 24 | units | implemented | - **SL quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_111 | 25 | column_mapping | mapped-or-extra | - **Thứ tự**: số thứ tự dòng trong đơn |
| biz_111 | 26 | units | implemented | - **Giá đơn vị**: đơn giá |
| biz_111 | 27 | column_mapping | mapped-or-extra | - **SL**: số lượng |
| biz_111 | 28 | column_mapping | mapped-or-extra | - **T.Tiền**: thành tiền sau giảm |
| biz_111 | 29 | column_mapping | mapped-or-extra | - **ID SP**: mã hàng |
| biz_111 | 30 | column_mapping | mapped-or-extra | - **Ma don**: mã đơn |
| biz_111 | 31 | units | implemented | - **Đơn vị (tính)**: đơn vị tính |
| biz_111 | 34 | column_mapping | mapped-or-extra | - **SKU**: mã hàng |
| biz_111 | 35 | column_mapping | mapped-or-extra | - **Giá**: giá bán hiện tại |
| biz_111 | 36 | units | implemented | - **Đơn vị**: đơn vị cơ bản |
| biz_111 | 37 | column_mapping | mapped-or-extra | - **Nhom hang**: nhóm hàng |
| biz_111 | 38 | column_mapping | mapped-or-extra | - **Sản phẩm**: tên |
| biz_111 | 41 | column_mapping | mapped-or-extra | - **ma_kh**: mã khách |
| biz_111 | 42 | column_mapping | mapped-or-extra | - **Nhóm**: nhóm khách |
| biz_111 | 43 | column_mapping | mapped-or-extra | - **Phone**: số điện thoại |
| biz_111 | 44 | column_mapping | mapped-or-extra | - **Addr**: địa chỉ |
| biz_111 | 45 | column_mapping | mapped-or-extra | - **Khách lẻ/sỉ**: tên |
| biz_111 | 48 | column_mapping | mapped-or-extra | - **Thời gian thu**: thời điểm thu |
| biz_111 | 49 | column_mapping | mapped-or-extra | - **Phương thức**: hình thức thanh toán |
| biz_111 | 50 | column_mapping | mapped-or-extra | - **Tiền**: số tiền |
| biz_111 | 51 | column_mapping | mapped-or-extra | - **Mã phiếu thu**: mã phiếu thu |
| biz_111 | 52 | column_mapping | mapped-or-extra | - **Số HĐ**: mã đơn |
| biz_111 | 55 | dates | implemented | - Dữ liệu có đến hết 19/08/2026. |
| biz_111 | 56 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền** là số tiền trả lần đó; **Tổng bill** là số khách phải trả cho cả đơn. |
| biz_111 | 56 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền** là số tiền trả lần đó; **Tổng bill** là số khách phải trả cho cả đơn. |
| biz_111 | 57 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_111 | 58 | units | implemented | - Bánh croissant: 1 hộp = 6 cái |
| biz_111 | 59 | units | implemented | - Bánh tiramisu: 1 hộp = 6 cái |
| biz_112 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng. |
| biz_112 | 5 | dates | implemented | File `So_chi_tiet_ban_hang_1.xlsx`, `So_chi_tiet_ban_hang_2026.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_112 | 13 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_112 | 14 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_112 | 15 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_112 | 16 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_112 | 17 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_112 | 18 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_112 | 19 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_112 | 20 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_112 | 21 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_112 | 24 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_112 | 25 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_112 | 26 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_112 | 27 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_112 | 28 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_112 | 29 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_112 | 30 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_112 | 31 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_112 | 32 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_112 | 35 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| biz_112 | 36 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| biz_112 | 37 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| biz_112 | 38 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_112 | 39 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| biz_112 | 40 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| biz_112 | 43 | dates | implemented | - Dữ liệu có đến hết 31/07/2026. |
| biz_112 | 44 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_112 | 45 | units | implemented | - Bánh croissant: 1 hộp = 6 cái |
| biz_112 | 46 | units | implemented | - Bánh tiramisu: 1 hộp = 6 cái |
| biz_113 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng chủ tiệm tự ghi trên Excel, một sheet: mỗi dòng một mặt hàng khách mua, không ghi mã đơn, không ghi tên khách. |
| biz_113 | 9 | units | implemented | - **DonVi**: đơn vị tính |
| biz_113 | 10 | column_mapping | mapped-or-extra | - **Ngày mua**: ngày bán |
| biz_113 | 11 | units | implemented | - **Số lượng lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_113 | 12 | column_mapping | mapped-or-extra | - **thanh_tien**: thành tiền sau giảm |
| biz_113 | 13 | column_mapping | mapped-or-extra | - **Đơn giá bán**: đơn giá |
| biz_113 | 14 | column_mapping | mapped-or-extra | - **SL bán**: số lượng |
| biz_113 | 15 | column_mapping | mapped-or-extra | - **Ghi chú TT**: trạng thái đơn |
| biz_113 | 16 | column_mapping | mapped-or-extra | - **Mặt hàng**: tên hàng |
| biz_113 | 19 | dates | implemented | - Dữ liệu có đến hết 09/08/2026. |
| biz_113 | 20 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_113 | 21 | units | implemented | - Xi măng Hà Tiên PCB40 bao 50kg: 1 tấn = 20 bao |
| biz_113 | 22 | units | implemented | - Xi măng INSEE Power-S bao 50kg: 1 tấn = 20 bao |
| biz_113 | 23 | units | implemented | - Cát xây tô: 1 xe 4m3 = 4 m3 |
| biz_113 | 24 | units | implemented | - Cát bê tông: 1 xe 4m3 = 4 m3 |
| biz_113 | 25 | units | implemented | - Cát san lấp: 1 xe 4m3 = 4 m3 |
| biz_113 | 26 | units | implemented | - Đá 1x2: 1 xe 4m3 = 4 m3 |
| biz_113 | 27 | units | implemented | - Đá 4x6: 1 xe 4m3 = 4 m3 |
| biz_113 | 28 | units | implemented | - Đá mi bụi: 1 xe 4m3 = 4 m3 |
| biz_113 | 29 | units | implemented | - Gạch ống 8x8x18 Tuynel: 1 thiên = 1000 viên |
| biz_113 | 30 | units | implemented | - Gạch thẻ đặc 4x8x18: 1 thiên = 1000 viên |
| biz_113 | 31 | units | implemented | - Băng keo điện Nano 20 yard: 1 cây = 10 cuộn |
| biz_113 | 32 | units | implemented | - Lưới B40 mạ kẽm khổ 1.5m: 1 cuộn 10m = 10 m |
| biz_113 | 33 | units | implemented | - Ngói Đồng Nai 22 viên/m2: 1 thiên = 1000 viên |
| biz_113 | 34 | units | implemented | - Bạt xanh cam khổ 4m: 1 cuộn 4x50m = 200 m2 |
| biz_114 | 3 | column_mapping | mapped-or-extra | Một file phẳng, mỗi dòng một bản ghi (một dòng hàng trong đơn). |
| biz_114 | 9 | column_mapping | mapped-or-extra | - **Giá bán lẻ**: đơn giá |
| biz_114 | 10 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_114 | 11 | column_mapping | mapped-or-extra | - **Mã GD**: mã đơn |
| biz_114 | 12 | units | implemented | - **Quy ra ĐV lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_114 | 13 | column_mapping | mapped-or-extra | - **Sluong**: số lượng |
| biz_114 | 14 | column_mapping | mapped-or-extra | - **Sản phẩm**: tên hàng |
| biz_114 | 15 | column_mapping | mapped-or-extra | - **Tổng**: thành tiền sau giảm |
| biz_114 | 16 | column_mapping | mapped-or-extra | - **Tên khách**: tên khách (Khách lẻ nếu không lưu) |
| biz_114 | 17 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_114 | 18 | column_mapping | mapped-or-extra | - **trang_thai**: trạng thái đơn |
| biz_114 | 21 | dates | implemented | - Dữ liệu có đến hết 21/06/2026. |
| biz_114 | 22 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_114 | 23 | units | implemented | - Xi măng Hà Tiên PCB40 bao 50kg: 1 tấn = 20 bao |
| biz_114 | 24 | units | implemented | - Xi măng INSEE Power-S bao 50kg: 1 tấn = 20 bao |
| biz_114 | 25 | units | implemented | - Cát xây tô: 1 xe 4m3 = 4 m3 |
| biz_114 | 26 | units | implemented | - Cát bê tông: 1 xe 4m3 = 4 m3 |
| biz_114 | 27 | units | implemented | - Cát san lấp: 1 xe 4m3 = 4 m3 |
| biz_114 | 28 | units | implemented | - Đá 1x2: 1 xe 4m3 = 4 m3 |
| biz_114 | 29 | units | implemented | - Đá 4x6: 1 xe 4m3 = 4 m3 |
| biz_114 | 30 | units | implemented | - Đá mi bụi: 1 xe 4m3 = 4 m3 |
| biz_114 | 31 | units | implemented | - Gạch ống 8x8x18 Tuynel: 1 thiên = 1000 viên |
| biz_114 | 32 | units | implemented | - Gạch thẻ đặc 4x8x18: 1 thiên = 1000 viên |
| biz_114 | 33 | units | implemented | - Băng keo điện Nano 20 yard: 1 cây = 10 cuộn |
| biz_114 | 34 | units | implemented | - Lưới B40 mạ kẽm khổ 1.5m: 1 cuộn 10m = 10 m |
| biz_114 | 35 | units | implemented | - Ngói Đồng Nai 22 viên/m2: 1 thiên = 1000 viên |
| biz_115 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_115 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_115 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_115 | 5 | dates | implemented | File `So_chi_tiet_ban_hang.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_115 | 14 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_115 | 15 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_115 | 16 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_115 | 17 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_115 | 18 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_115 | 19 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_115 | 20 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_115 | 21 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_115 | 22 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_115 | 23 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_115 | 26 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| biz_115 | 27 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| biz_115 | 28 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| biz_115 | 29 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_115 | 30 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| biz_115 | 33 | column_mapping | mapped-or-extra | - **Ngày giao hàng**: ngày giao |
| biz_115 | 34 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_115 | 35 | column_mapping | mapped-or-extra | - **Lần giao**: đợt giao (1, 2, 3) |
| biz_115 | 36 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_115 | 37 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_115 | 38 | units | implemented | - **Số lượng giao**: số lượng đã đổi ra đơn vị cơ bản |
| biz_115 | 39 | column_mapping | mapped-or-extra | - **Biển số xe**: biển số xe |
| biz_115 | 40 | column_mapping | mapped-or-extra | - **Người giao hàng**: tài xế |
| biz_115 | 43 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_115 | 44 | column_mapping | mapped-or-extra | - **Số ngày được nợ**: số ngày được nợ |
| biz_115 | 45 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: hạn thanh toán |
| biz_115 | 48 | dates | implemented | - Dữ liệu có đến hết 16/05/2026. |
| biz_115 | 49 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: chỉ đơn bán nợ có hạn. **Hạn thanh toán** là ngày khách phải trả hết đơn; **Số ngày được nợ** là số ngày được nợ, tính từ ngày đặt. |
| biz_115 | 50 | units | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_115 | 50 | dates | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_115 | 51 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_115 | 52 | units | implemented | - Xi măng Hà Tiên PCB40 bao 50kg: 1 tấn = 20 bao |
| biz_115 | 53 | units | implemented | - Xi măng INSEE Power-S bao 50kg: 1 tấn = 20 bao |
| biz_115 | 54 | units | implemented | - Cát xây tô: 1 xe 4m3 = 4 m3 |
| biz_115 | 55 | units | implemented | - Cát bê tông: 1 xe 4m3 = 4 m3 |
| biz_115 | 56 | units | implemented | - Cát san lấp: 1 xe 4m3 = 4 m3 |
| biz_115 | 57 | units | implemented | - Đá 1x2: 1 xe 4m3 = 4 m3 |
| biz_115 | 58 | units | implemented | - Đá 4x6: 1 xe 4m3 = 4 m3 |
| biz_115 | 59 | units | implemented | - Đá mi bụi: 1 xe 4m3 = 4 m3 |
| biz_115 | 60 | units | implemented | - Gạch ống 8x8x18 Tuynel: 1 thiên = 1000 viên |
| biz_115 | 61 | units | implemented | - Gạch thẻ đặc 4x8x18: 1 thiên = 1000 viên |
| biz_115 | 62 | units | implemented | - Băng keo điện Nano 20 yard: 1 cây = 10 cuộn |
| biz_115 | 63 | units | implemented | - Lưới B40 mạ kẽm khổ 1.5m: 1 cuộn 10m = 10 m |
| biz_115 | 64 | units | implemented | - Ngói Đồng Nai 22 viên/m2: 1 thiên = 1000 viên |
| biz_115 | 65 | units | implemented | - Bạt xanh cam khổ 4m: 1 cuộn 4x50m = 200 m2 |
| biz_116 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file hoặc một sheet. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_116 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file hoặc một sheet. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_116 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi báo cáo, danh sách một file hoặc một sheet. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng của đơn; sổ không có mã hàng, nối với danh sách hàng hóa qua tên hàng hóa. Ngày dạng dd/mm/yyyy. |
| biz_116 | 5 | ledger_semantics | partial | Các danh sách `So_chi_tiet_ban_hang`, `Danh sách hàng hóa`, `Bảng kê phiếu giao hàng`, `Chi tiết công nợ theo hạn` nằm chung file `Bao_cao_ban_hang.xlsx`, mỗi danh sách một sheet. |
| biz_116 | 11 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_116 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_116 | 13 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_116 | 14 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_116 | 15 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_116 | 16 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_116 | 17 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_116 | 18 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_116 | 19 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_116 | 20 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_116 | 23 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| biz_116 | 24 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| biz_116 | 25 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| biz_116 | 26 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_116 | 27 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| biz_116 | 30 | column_mapping | mapped-or-extra | - **Ngày giao hàng**: ngày giao |
| biz_116 | 31 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_116 | 32 | column_mapping | mapped-or-extra | - **Lần giao**: đợt giao (1, 2, 3) |
| biz_116 | 33 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_116 | 34 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_116 | 35 | units | implemented | - **Số lượng giao**: số lượng đã đổi ra đơn vị cơ bản |
| biz_116 | 36 | column_mapping | mapped-or-extra | - **Biển số xe**: biển số xe |
| biz_116 | 37 | column_mapping | mapped-or-extra | - **Người giao hàng**: tài xế |
| biz_116 | 40 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_116 | 41 | column_mapping | mapped-or-extra | - **Số ngày được nợ**: số ngày được nợ |
| biz_116 | 42 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: hạn thanh toán |
| biz_116 | 45 | dates | implemented | - Dữ liệu có đến hết 03/09/2026. |
| biz_116 | 46 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: chỉ đơn bán nợ có hạn. **Hạn thanh toán** là ngày khách phải trả hết đơn; **Số ngày được nợ** là số ngày được nợ, tính từ ngày đặt. |
| biz_116 | 47 | units | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_116 | 47 | dates | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_116 | 48 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_116 | 49 | units | implemented | - Xi măng Hà Tiên PCB40 bao 50kg: 1 tấn = 20 bao |
| biz_116 | 50 | units | implemented | - Xi măng INSEE Power-S bao 50kg: 1 tấn = 20 bao |
| biz_116 | 51 | units | implemented | - Cát xây tô: 1 xe 4m3 = 4 m3 |
| biz_116 | 52 | units | implemented | - Cát bê tông: 1 xe 4m3 = 4 m3 |
| biz_116 | 53 | units | implemented | - Cát san lấp: 1 xe 4m3 = 4 m3 |
| biz_116 | 54 | units | implemented | - Đá 1x2: 1 xe 4m3 = 4 m3 |
| biz_116 | 55 | units | implemented | - Đá 4x6: 1 xe 4m3 = 4 m3 |
| biz_116 | 56 | units | implemented | - Đá mi bụi: 1 xe 4m3 = 4 m3 |
| biz_116 | 57 | units | implemented | - Gạch ống 8x8x18 Tuynel: 1 thiên = 1000 viên |
| biz_116 | 58 | units | implemented | - Gạch thẻ đặc 4x8x18: 1 thiên = 1000 viên |
| biz_116 | 59 | units | implemented | - Băng keo điện Nano 20 yard: 1 cây = 10 cuộn |
| biz_116 | 60 | units | implemented | - Lưới B40 mạ kẽm khổ 1.5m: 1 cuộn 10m = 10 m |
| biz_116 | 61 | units | implemented | - Ngói Đồng Nai 22 viên/m2: 1 thiên = 1000 viên |
| biz_116 | 62 | units | implemented | - Bạt xanh cam khổ 4m: 1 cuộn 4x50m = 200 m2 |
| biz_117 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet. |
| biz_117 | 15 | row_kinds | partial | - **Giờ**: giờ đặt đơn (dòng trả hàng: lúc trả) |
| biz_117 | 16 | column_mapping | mapped-or-extra | - **Mã phiếu**: mã đơn |
| biz_117 | 17 | column_mapping | mapped-or-extra | - **TenKH**: tên khách (Khách lẻ nếu không lưu) |
| biz_117 | 18 | column_mapping | mapped-or-extra | - **Ngày lập**: ngày bán |
| biz_117 | 19 | column_mapping | mapped-or-extra | - **Tiền**: thành tiền sau giảm |
| biz_117 | 20 | column_mapping | mapped-or-extra | - **Ghi chú TT**: trạng thái đơn |
| biz_117 | 21 | column_mapping | mapped-or-extra | - **Giá**: đơn giá |
| biz_117 | 22 | units | implemented | - **DonVi**: đơn vị tính |
| biz_117 | 23 | column_mapping | mapped-or-extra | - **Số lượng hàng**: số lượng |
| biz_117 | 24 | column_mapping | mapped-or-extra | - **Tên SP**: tên hàng |
| biz_117 | 27 | units | implemented | - **Hàng**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_117 | 28 | units | implemented | - **ĐV lớn**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_117 | 29 | units | implemented | - **ĐV nhỏ**: đơn vị cơ bản |
| biz_117 | 30 | units | implemented | - **Hệ số QĐ**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_117 | 33 | units | implemented | - **Tồn thực**: tồn kho (đơn vị cơ bản) |
| biz_117 | 34 | units | implemented | - **Đơn vị**: đơn vị cơ bản |
| biz_117 | 35 | column_mapping | mapped-or-extra | - **Product**: tên hàng |
| biz_117 | 38 | units | implemented | - **ĐV gốc**: đơn vị cơ bản |
| biz_117 | 39 | column_mapping | mapped-or-extra | - **Biển số xe**: biển số xe |
| biz_117 | 40 | column_mapping | mapped-or-extra | - **Mã bill**: mã đơn |
| biz_117 | 41 | column_mapping | mapped-or-extra | - **Lượt giao**: đợt giao (1, 2, 3) |
| biz_117 | 42 | units | implemented | - **SL thực giao**: số lượng đã đổi ra đơn vị cơ bản |
| biz_117 | 43 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_117 | 44 | column_mapping | mapped-or-extra | - **Ngày chở**: ngày giao |
| biz_117 | 45 | column_mapping | mapped-or-extra | - **Người chở**: tài xế |
| biz_117 | 48 | column_mapping | mapped-or-extra | - **So hoa don**: mã đơn |
| biz_117 | 49 | column_mapping | mapped-or-extra | - **Hạn nợ (ngày)**: số ngày được nợ |
| biz_117 | 50 | column_mapping | mapped-or-extra | - **Han tra**: hạn thanh toán |
| biz_117 | 53 | column_mapping | mapped-or-extra | - **Số phiếu**: mã phiếu nhập |
| biz_117 | 54 | column_mapping | mapped-or-extra | - **Product**: tên hàng |
| biz_117 | 55 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| biz_117 | 56 | units | implemented | - **ĐVT**: đơn vị nhập |
| biz_117 | 57 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| biz_117 | 58 | column_mapping | mapped-or-extra | - **Nội dung**: ghi chú |
| biz_117 | 59 | column_mapping | mapped-or-extra | - **Nhà cung cấp**: nhà cung cấp |
| biz_117 | 60 | column_mapping | mapped-or-extra | - **SL nhập**: số lượng nhập |
| biz_117 | 61 | units | implemented | - **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_117 | 64 | column_mapping | mapped-or-extra | - **Ngày áp dụng**: ngày bắt đầu áp dụng giá |
| biz_117 | 65 | column_mapping | mapped-or-extra | - **Giá cũ**: giá trước lần đổi (trống ở dòng đầu mỗi mặt hàng) |
| biz_117 | 66 | units | implemented | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| biz_117 | 66 | ledger_semantics | partial | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| biz_117 | 67 | column_mapping | mapped-or-extra | - **TenHang**: tên hàng |
| biz_117 | 70 | dates | implemented | - Dữ liệu có đến hết 20/05/2026. |
| biz_117 | 71 | row_kinds | implemented | - **Trả hàng**: hàng trả ghi số lượng âm, cùng mã đơn với đơn đã bán: đơn có dòng số lượng âm là đơn có trả hàng. |
| biz_117 | 72 | units | implemented | - **Tồn kho**: **Tồn thực** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_117 | 72 | dates | implemented | - **Tồn kho**: **Tồn thực** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_117 | 73 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: chỉ đơn bán nợ có hạn. **Han tra** là ngày khách phải trả hết đơn; **Hạn nợ (ngày)** là số ngày được nợ, tính từ ngày đặt. |
| biz_117 | 74 | units | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lượt giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **SL thực giao** tính theo đơn vị cơ bản. |
| biz_117 | 74 | dates | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lượt giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **SL thực giao** tính theo đơn vị cơ bản. |
| biz_117 | 75 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| biz_117 | 76 | units | implemented | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_117 | 76 | ledger_semantics | partial | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_117 | 77 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhMuc.xlsx`. |
| biz_118 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng. |
| biz_118 | 5 | dates | implemented | File `So_chi_tiet_ban_hang.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_118 | 14 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_118 | 15 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_118 | 16 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_118 | 17 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_118 | 18 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_118 | 19 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_118 | 20 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_118 | 21 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_118 | 22 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_118 | 23 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_118 | 26 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| biz_118 | 27 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| biz_118 | 28 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| biz_118 | 29 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_118 | 32 | column_mapping | mapped-or-extra | - **Ngày giao hàng**: ngày giao |
| biz_118 | 33 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_118 | 34 | column_mapping | mapped-or-extra | - **Lần giao**: đợt giao (1, 2, 3) |
| biz_118 | 35 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_118 | 36 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_118 | 37 | units | implemented | - **Số lượng giao**: số lượng đã đổi ra đơn vị cơ bản |
| biz_118 | 38 | column_mapping | mapped-or-extra | - **Biển số xe**: biển số xe |
| biz_118 | 39 | column_mapping | mapped-or-extra | - **Người giao hàng**: tài xế |
| biz_118 | 42 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_118 | 43 | column_mapping | mapped-or-extra | - **Số ngày được nợ**: số ngày được nợ |
| biz_118 | 44 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: hạn thanh toán |
| biz_118 | 47 | dates | implemented | - Dữ liệu có đến hết 10/09/2026. |
| biz_118 | 48 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: chỉ đơn bán nợ có hạn. **Hạn thanh toán** là ngày khách phải trả hết đơn; **Số ngày được nợ** là số ngày được nợ, tính từ ngày đặt. |
| biz_118 | 49 | units | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_118 | 49 | dates | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lần giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| biz_118 | 50 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_118 | 51 | units | implemented | - Xi măng Hà Tiên PCB40 bao 50kg: 1 tấn = 20 bao |
| biz_118 | 52 | units | implemented | - Xi măng INSEE Power-S bao 50kg: 1 tấn = 20 bao |
| biz_118 | 53 | units | implemented | - Cát xây tô: 1 xe 4m3 = 4 m3 |
| biz_118 | 54 | units | implemented | - Cát bê tông: 1 xe 4m3 = 4 m3 |
| biz_118 | 55 | units | implemented | - Cát san lấp: 1 xe 4m3 = 4 m3 |
| biz_118 | 56 | units | implemented | - Đá 1x2: 1 xe 4m3 = 4 m3 |
| biz_118 | 57 | units | implemented | - Đá 4x6: 1 xe 4m3 = 4 m3 |
| biz_118 | 58 | units | implemented | - Đá mi bụi: 1 xe 4m3 = 4 m3 |
| biz_118 | 59 | units | implemented | - Gạch ống 8x8x18 Tuynel: 1 thiên = 1000 viên |
| biz_118 | 60 | units | implemented | - Gạch thẻ đặc 4x8x18: 1 thiên = 1000 viên |
| biz_118 | 61 | units | implemented | - Băng keo điện Nano 20 yard: 1 cây = 10 cuộn |
| biz_118 | 62 | units | implemented | - Lưới B40 mạ kẽm khổ 1.5m: 1 cuộn 10m = 10 m |
| biz_118 | 63 | units | implemented | - Ngói Đồng Nai 22 viên/m2: 1 thiên = 1000 viên |
| biz_118 | 64 | units | implemented | - Bạt xanh cam khổ 4m: 1 cuộn 4x50m = 200 m2 |
| biz_119 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_119 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_119 | 5 | dates | implemented | File `DanhSachHoaDon.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_119 | 20 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_119 | 21 | column_mapping | mapped-or-extra | - **Thời gian**: ngày bán |
| biz_119 | 22 | column_mapping | mapped-or-extra | - **Mã KH**: mã khách (trống nếu khách lẻ) |
| biz_119 | 23 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_119 | 24 | column_mapping | mapped-or-extra | - **Tổng tiền hàng**: tổng tiền hàng của đơn (cộng thành tiền các dòng), trước giảm giá của đơn |
| biz_119 | 25 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_119 | 26 | column_mapping | mapped-or-extra | - **Khách đã trả**: đã thanh toán |
| biz_119 | 27 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_119 | 28 | column_mapping | mapped-or-extra | - **Thời gian tạo**: thời điểm đặt đơn (ngày giờ) |
| biz_119 | 29 | grain | implemented | - **Tổng sau giảm giá**: tổng tiền đơn |
| biz_119 | 30 | ledger_semantics | partial | - **Còn nợ**: còn nợ |
| biz_119 | 33 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_119 | 34 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 35 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_119 | 36 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_119 | 37 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_119 | 38 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_119 | 39 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_119 | 40 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_119 | 41 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong đơn |
| biz_119 | 44 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 45 | column_mapping | mapped-or-extra | - **Tên hàng**: tên |
| biz_119 | 46 | column_mapping | mapped-or-extra | - **Nhóm hàng(3 Cấp)**: nhóm hàng |
| biz_119 | 47 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| biz_119 | 48 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_119 | 51 | column_mapping | mapped-or-extra | - **Mã khách hàng**: mã khách |
| biz_119 | 52 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên |
| biz_119 | 53 | column_mapping | mapped-or-extra | - **Điện thoại**: số điện thoại |
| biz_119 | 54 | column_mapping | mapped-or-extra | - **Địa chỉ**: địa chỉ |
| biz_119 | 57 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 58 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_119 | 59 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_119 | 60 | units | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_119 | 60 | dates | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_119 | 63 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_119 | 64 | column_mapping | mapped-or-extra | - **Thời gian**: ngày nhập |
| biz_119 | 65 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| biz_119 | 66 | column_mapping | mapped-or-extra | - **Cần trả NCC**: tổng tiền phiếu nhập |
| biz_119 | 67 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái phiếu nhập |
| biz_119 | 68 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| biz_119 | 71 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_119 | 72 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 73 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_119 | 74 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_119 | 75 | units | implemented | - **Số lượng (ĐVT cơ bản)**: số lượng nhập (đơn vị cơ bản) |
| biz_119 | 78 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_119 | 79 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong đơn |
| biz_119 | 80 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_119 | 81 | units | implemented | - **Số lượng (ĐVT cơ bản)**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| biz_119 | 82 | row_kinds | implemented | - **Số lượng trả (ĐVT cơ bản)**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_119 | 82 | units | implemented | - **Số lượng trả (ĐVT cơ bản)**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_119 | 85 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 86 | column_mapping | mapped-or-extra | - **Hoạt chất**: hoạt chất (trống với thực phẩm chức năng, vật tư) |
| biz_119 | 87 | ledger_semantics | partial | - **Thuốc kê đơn**: thuốc kê đơn |
| biz_119 | 90 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_119 | 91 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| biz_119 | 92 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_119 | 93 | units | implemented | - **ĐVT**: đơn vị tính |
| biz_119 | 94 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_119 | 95 | units | implemented | - **Đơn giá**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_119 | 96 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_119 | 97 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_119 | 100 | dates | implemented | - Dữ liệu có đến hết 13/07/2026. |
| biz_119 | 101 | dates | implemented | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_119 | 101 | ledger_semantics | partial | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_119 | 102 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_119 | 102 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_119 | 103 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_119 | 104 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_119 | 104 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_119 | 105 | multi_value_columns | implemented | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_119 | 105 | ledger_semantics | partial | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_119 | 106 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_119 | 107 | units | implemented | - Panadol Extra hộp 15 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_119 | 108 | units | implemented | - Panadol Extra hộp 15 vỉ x 12 viên: 1 hộp = 180 viên |
| biz_119 | 109 | units | implemented | - Hapacol 250 hộp 24 gói: 1 hộp = 24 gói |
| biz_119 | 110 | units | implemented | - Panadol 500mg hộp 10 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_119 | 111 | units | implemented | - Panadol 500mg hộp 10 vỉ x 12 viên: 1 hộp = 120 viên |
| biz_119 | 112 | units | implemented | - Tiffy Dey hộp 25 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_119 | 113 | units | implemented | - Tiffy Dey hộp 25 vỉ x 4 viên: 1 hộp = 100 viên |
| biz_119 | 114 | units | implemented | - Berberin 100mg Mekophar chai 100 viên: 1 chai = 100 viên |
| biz_119 | 115 | units | implemented | - Oresol 245 DHG hộp 20 gói: 1 hộp = 20 gói |
| biz_119 | 116 | units | implemented | - Amoxicillin 500mg Domesco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 117 | units | implemented | - Amoxicillin 500mg Domesco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 118 | units | implemented | - Salonpas cao dán hộp 24 gói x 10 miếng: 1 hộp = 24 gói |
| biz_119 | 119 | units | implemented | - Decolgen Forte hộp 30 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_119 | 120 | units | implemented | - Decolgen Forte hộp 30 vỉ x 4 viên: 1 hộp = 120 viên |
| biz_119 | 121 | units | implemented | - Khẩu trang y tế 4 lớp Khánh An hộp 50 cái: 1 hộp = 50 cái |
| biz_119 | 122 | units | implemented | - Smecta hộp 30 gói: 1 hộp = 30 gói |
| biz_119 | 123 | units | implemented | - Efferalgan 500mg viên sủi hộp 4 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_119 | 124 | units | implemented | - Efferalgan 500mg viên sủi hộp 4 vỉ x 4 viên: 1 hộp = 16 viên |
| biz_119 | 125 | units | implemented | - Phosphalugel hộp 26 gói: 1 hộp = 26 gói |
| biz_119 | 126 | units | implemented | - Strepsils Cool hộp 2 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_119 | 127 | units | implemented | - Strepsils Cool hộp 2 vỉ x 12 viên: 1 hộp = 24 viên |
| biz_119 | 128 | units | implemented | - Clorpheniramin 4mg DHG hộp 10 vỉ x 20 viên: 1 hộp = 10 vỉ |
| biz_119 | 129 | units | implemented | - Yumangel hộp 20 gói: 1 hộp = 20 gói |
| biz_119 | 130 | units | implemented | - Cefuroxim 500mg Vidipha hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 131 | units | implemented | - Cefuroxim 500mg Vidipha hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 132 | units | implemented | - Băng cá nhân Urgo Transparent hộp 100 miếng: 1 hộp = 100 miếng |
| biz_119 | 133 | units | implemented | - Hapacol 150 hộp 24 gói: 1 hộp = 24 gói |
| biz_119 | 134 | units | implemented | - Eugica hộp 10 vỉ x 10 viên nang: 1 vỉ = 10 viên |
| biz_119 | 135 | units | implemented | - Eugica hộp 10 vỉ x 10 viên nang: 1 hộp = 100 viên |
| biz_119 | 136 | units | implemented | - UPSA-C 1g viên sủi tuýp 10 viên: 1 tuýp = 10 viên |
| biz_119 | 137 | units | implemented | - Lorastad 10mg Stella hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 138 | units | implemented | - Lorastad 10mg Stella hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 139 | units | implemented | - Cetirizin 10mg Domesco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 140 | units | implemented | - Cetirizin 10mg Domesco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 141 | units | implemented | - Amlodipin 5mg Domesco hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 142 | units | implemented | - Amlodipin 5mg Domesco hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_119 | 143 | units | implemented | - Panadol Cảm Cúm hộp 15 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_119 | 144 | units | implemented | - Panadol Cảm Cúm hộp 15 vỉ x 12 viên: 1 hộp = 180 viên |
| biz_119 | 145 | units | implemented | - Alaxan hộp 25 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_119 | 146 | units | implemented | - Alaxan hộp 25 vỉ x 4 viên: 1 hộp = 100 viên |
| biz_119 | 147 | units | implemented | - Gofen 400 hộp 5 vỉ x 10 viên nang: 1 vỉ = 10 viên |
| biz_119 | 148 | units | implemented | - Gofen 400 hộp 5 vỉ x 10 viên nang: 1 hộp = 50 viên |
| biz_119 | 149 | units | implemented | - Acemuc Kids 200mg hộp 30 gói: 1 hộp = 30 gói |
| biz_119 | 150 | units | implemented | - Gaviscon hộp 24 gói x 10ml: 1 hộp = 24 gói |
| biz_119 | 151 | units | implemented | - Enterogermina 2 tỷ/5ml hộp 20 ống: 1 hộp = 20 ống |
| biz_119 | 152 | units | implemented | - Omeprazol 20mg DHG hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 153 | units | implemented | - Omeprazol 20mg DHG hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_119 | 154 | units | implemented | - Vitamin C 500mg Quapharco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 155 | units | implemented | - Vitamin C 500mg Quapharco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 156 | units | implemented | - Efticol 0,9% lốc 10 lọ x 10ml: 1 lốc = 10 lọ |
| biz_119 | 157 | units | implemented | - Magne-B6 Corbière hộp 5 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 158 | units | implemented | - Magne-B6 Corbière hộp 5 vỉ x 10 viên: 1 hộp = 50 viên |
| biz_119 | 159 | units | implemented | - Loperamid 2mg Domesco hộp 5 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 160 | units | implemented | - Loperamid 2mg Domesco hộp 5 vỉ x 10 viên: 1 hộp = 50 viên |
| biz_119 | 161 | units | implemented | - Metformin Stella 500mg hộp 6 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 162 | units | implemented | - Metformin Stella 500mg hộp 6 vỉ x 10 viên: 1 hộp = 60 viên |
| biz_119 | 163 | units | implemented | - Clarityne 10mg hộp 1 vỉ x 10 viên: 1 hộp = 10 viên |
| biz_119 | 164 | units | implemented | - Zyrtec 10mg hộp 1 vỉ x 10 viên: 1 hộp = 10 viên |
| biz_119 | 165 | units | implemented | - Telfast HD 180mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 166 | units | implemented | - Telfast HD 180mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_119 | 167 | units | implemented | - Hagifen 400mg DHG hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 168 | units | implemented | - Hagifen 400mg DHG hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 169 | units | implemented | - Enervon hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 170 | units | implemented | - Enervon hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 171 | units | implemented | - Savi Losartan 50mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 172 | units | implemented | - Savi Losartan 50mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_119 | 173 | units | implemented | - Air-X 80mg viên nhai hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 174 | units | implemented | - Air-X 80mg viên nhai hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_119 | 175 | units | implemented | - Biosubtyl-II hộp 25 gói: 1 hộp = 25 gói |
| biz_119 | 176 | units | implemented | - Berocca Performance viên sủi tuýp 10 viên: 1 tuýp = 10 viên |
| biz_119 | 177 | units | implemented | - Prednisolon 5mg Boston chai 500 viên: 1 chai = 500 viên |
| biz_119 | 178 | units | implemented | - Bio-acimin Gold men vi sinh hộp 30 gói: 1 hộp = 30 gói |
| biz_119 | 179 | units | implemented | - Boganic Traphaco hộp 5 vỉ x 20 viên: 1 vỉ = 20 viên |
| biz_119 | 180 | units | implemented | - Boganic Traphaco hộp 5 vỉ x 20 viên: 1 hộp = 100 viên |
| biz_119 | 181 | units | implemented | - Calcium Corbière Extra 10ml hộp 30 ống: 1 hộp = 30 ống |
| biz_119 | 182 | units | implemented | - Bisolvon 8mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_119 | 183 | units | implemented | - Bisolvon 8mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_120 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_120 | 5 | dates | implemented | File `DanhSachHoaDon.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_120 | 20 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_120 | 21 | column_mapping | mapped-or-extra | - **Thời gian**: ngày bán |
| biz_120 | 22 | column_mapping | mapped-or-extra | - **Mã KH**: mã khách (trống nếu khách lẻ) |
| biz_120 | 23 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_120 | 24 | column_mapping | mapped-or-extra | - **Tổng tiền hàng**: tổng tiền hàng của đơn (cộng thành tiền các dòng), trước giảm giá của đơn |
| biz_120 | 25 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_120 | 26 | column_mapping | mapped-or-extra | - **Khách đã trả**: đã thanh toán |
| biz_120 | 27 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_120 | 28 | column_mapping | mapped-or-extra | - **Thời gian tạo**: thời điểm đặt đơn (ngày giờ) |
| biz_120 | 29 | ledger_semantics | partial | - **Còn nợ**: còn nợ |
| biz_120 | 30 | column_mapping | mapped-or-extra | - **Kênh bán**: kênh bán |
| biz_120 | 31 | column_mapping | mapped-or-extra | - **Ghi chú**: cột trống, không có dữ liệu |
| biz_120 | 34 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_120 | 35 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 36 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_120 | 37 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_120 | 38 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_120 | 39 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_120 | 40 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_120 | 41 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_120 | 44 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 45 | column_mapping | mapped-or-extra | - **Tên hàng**: tên |
| biz_120 | 46 | column_mapping | mapped-or-extra | - **Nhóm hàng(3 Cấp)**: nhóm hàng |
| biz_120 | 47 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| biz_120 | 48 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_120 | 49 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| biz_120 | 50 | column_mapping | mapped-or-extra | - **Thời gian tạo**: ngày tạo mặt hàng trên phần mềm |
| biz_120 | 53 | column_mapping | mapped-or-extra | - **Mã khách hàng**: mã khách |
| biz_120 | 54 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên |
| biz_120 | 55 | column_mapping | mapped-or-extra | - **Điện thoại**: số điện thoại |
| biz_120 | 56 | column_mapping | mapped-or-extra | - **Địa chỉ**: địa chỉ |
| biz_120 | 59 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 60 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_120 | 61 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_120 | 62 | units | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_120 | 62 | dates | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_120 | 65 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_120 | 66 | column_mapping | mapped-or-extra | - **Thời gian**: ngày nhập |
| biz_120 | 67 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| biz_120 | 68 | column_mapping | mapped-or-extra | - **Cần trả NCC**: tổng tiền phiếu nhập |
| biz_120 | 69 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái phiếu nhập |
| biz_120 | 70 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| biz_120 | 73 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_120 | 74 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 75 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_120 | 76 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_120 | 77 | units | implemented | - **Số lượng (ĐVT cơ bản)**: số lượng nhập (đơn vị cơ bản) |
| biz_120 | 80 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_120 | 81 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong đơn |
| biz_120 | 82 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_120 | 83 | units | implemented | - **Số lượng (ĐVT cơ bản)**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| biz_120 | 84 | row_kinds | implemented | - **Số lượng trả (ĐVT cơ bản)**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_120 | 84 | units | implemented | - **Số lượng trả (ĐVT cơ bản)**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_120 | 87 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 88 | column_mapping | mapped-or-extra | - **Hoạt chất**: hoạt chất (trống với thực phẩm chức năng, vật tư) |
| biz_120 | 89 | ledger_semantics | partial | - **Thuốc kê đơn**: thuốc kê đơn |
| biz_120 | 92 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_120 | 93 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| biz_120 | 94 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_120 | 95 | units | implemented | - **ĐVT**: đơn vị tính |
| biz_120 | 96 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_120 | 97 | units | implemented | - **Đơn giá**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_120 | 98 | column_mapping | mapped-or-extra | - **Lô**: số lô |
| biz_120 | 99 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_120 | 102 | dates | implemented | - Dữ liệu có đến hết 12/06/2026. |
| biz_120 | 103 | dates | implemented | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_120 | 103 | ledger_semantics | partial | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_120 | 104 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_120 | 104 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_120 | 105 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_120 | 106 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_120 | 106 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_120 | 107 | multi_value_columns | implemented | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_120 | 107 | ledger_semantics | partial | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_120 | 108 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_120 | 109 | units | implemented | - Panadol Extra hộp 15 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_120 | 110 | units | implemented | - Panadol Extra hộp 15 vỉ x 12 viên: 1 hộp = 180 viên |
| biz_120 | 111 | units | implemented | - Hapacol 250 hộp 24 gói: 1 hộp = 24 gói |
| biz_120 | 112 | units | implemented | - Panadol 500mg hộp 10 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_120 | 113 | units | implemented | - Panadol 500mg hộp 10 vỉ x 12 viên: 1 hộp = 120 viên |
| biz_120 | 114 | units | implemented | - Tiffy Dey hộp 25 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_120 | 115 | units | implemented | - Tiffy Dey hộp 25 vỉ x 4 viên: 1 hộp = 100 viên |
| biz_120 | 116 | units | implemented | - Berberin 100mg Mekophar chai 100 viên: 1 chai = 100 viên |
| biz_120 | 117 | units | implemented | - Oresol 245 DHG hộp 20 gói: 1 hộp = 20 gói |
| biz_120 | 118 | units | implemented | - Amoxicillin 500mg Domesco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 119 | units | implemented | - Amoxicillin 500mg Domesco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 120 | units | implemented | - Salonpas cao dán hộp 24 gói x 10 miếng: 1 hộp = 24 gói |
| biz_120 | 121 | units | implemented | - Decolgen Forte hộp 30 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_120 | 122 | units | implemented | - Decolgen Forte hộp 30 vỉ x 4 viên: 1 hộp = 120 viên |
| biz_120 | 123 | units | implemented | - Khẩu trang y tế 4 lớp Khánh An hộp 50 cái: 1 hộp = 50 cái |
| biz_120 | 124 | units | implemented | - Smecta hộp 30 gói: 1 hộp = 30 gói |
| biz_120 | 125 | units | implemented | - Efferalgan 500mg viên sủi hộp 4 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_120 | 126 | units | implemented | - Efferalgan 500mg viên sủi hộp 4 vỉ x 4 viên: 1 hộp = 16 viên |
| biz_120 | 127 | units | implemented | - Phosphalugel hộp 26 gói: 1 hộp = 26 gói |
| biz_120 | 128 | units | implemented | - Strepsils Cool hộp 2 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_120 | 129 | units | implemented | - Strepsils Cool hộp 2 vỉ x 12 viên: 1 hộp = 24 viên |
| biz_120 | 130 | units | implemented | - Clorpheniramin 4mg DHG hộp 10 vỉ x 20 viên: 1 hộp = 10 vỉ |
| biz_120 | 131 | units | implemented | - Yumangel hộp 20 gói: 1 hộp = 20 gói |
| biz_120 | 132 | units | implemented | - Cefuroxim 500mg Vidipha hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 133 | units | implemented | - Cefuroxim 500mg Vidipha hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 134 | units | implemented | - Băng cá nhân Urgo Transparent hộp 100 miếng: 1 hộp = 100 miếng |
| biz_120 | 135 | units | implemented | - Hapacol 150 hộp 24 gói: 1 hộp = 24 gói |
| biz_120 | 136 | units | implemented | - Eugica hộp 10 vỉ x 10 viên nang: 1 vỉ = 10 viên |
| biz_120 | 137 | units | implemented | - Eugica hộp 10 vỉ x 10 viên nang: 1 hộp = 100 viên |
| biz_120 | 138 | units | implemented | - UPSA-C 1g viên sủi tuýp 10 viên: 1 tuýp = 10 viên |
| biz_120 | 139 | units | implemented | - Lorastad 10mg Stella hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 140 | units | implemented | - Lorastad 10mg Stella hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 141 | units | implemented | - Cetirizin 10mg Domesco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 142 | units | implemented | - Cetirizin 10mg Domesco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 143 | units | implemented | - Amlodipin 5mg Domesco hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 144 | units | implemented | - Amlodipin 5mg Domesco hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 145 | units | implemented | - Panadol Cảm Cúm hộp 15 vỉ x 12 viên: 1 vỉ = 12 viên |
| biz_120 | 146 | units | implemented | - Panadol Cảm Cúm hộp 15 vỉ x 12 viên: 1 hộp = 180 viên |
| biz_120 | 147 | units | implemented | - Alaxan hộp 25 vỉ x 4 viên: 1 vỉ = 4 viên |
| biz_120 | 148 | units | implemented | - Alaxan hộp 25 vỉ x 4 viên: 1 hộp = 100 viên |
| biz_120 | 149 | units | implemented | - Gofen 400 hộp 5 vỉ x 10 viên nang: 1 vỉ = 10 viên |
| biz_120 | 150 | units | implemented | - Gofen 400 hộp 5 vỉ x 10 viên nang: 1 hộp = 50 viên |
| biz_120 | 151 | units | implemented | - Acemuc Kids 200mg hộp 30 gói: 1 hộp = 30 gói |
| biz_120 | 152 | units | implemented | - Gaviscon hộp 24 gói x 10ml: 1 hộp = 24 gói |
| biz_120 | 153 | units | implemented | - Enterogermina 2 tỷ/5ml hộp 20 ống: 1 hộp = 20 ống |
| biz_120 | 154 | units | implemented | - Omeprazol 20mg DHG hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 155 | units | implemented | - Omeprazol 20mg DHG hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 156 | units | implemented | - Vitamin C 500mg Quapharco hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 157 | units | implemented | - Vitamin C 500mg Quapharco hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 158 | units | implemented | - Efticol 0,9% lốc 10 lọ x 10ml: 1 lốc = 10 lọ |
| biz_120 | 159 | units | implemented | - Magne-B6 Corbière hộp 5 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 160 | units | implemented | - Magne-B6 Corbière hộp 5 vỉ x 10 viên: 1 hộp = 50 viên |
| biz_120 | 161 | units | implemented | - Loperamid 2mg Domesco hộp 5 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 162 | units | implemented | - Loperamid 2mg Domesco hộp 5 vỉ x 10 viên: 1 hộp = 50 viên |
| biz_120 | 163 | units | implemented | - Metformin Stella 500mg hộp 6 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 164 | units | implemented | - Metformin Stella 500mg hộp 6 vỉ x 10 viên: 1 hộp = 60 viên |
| biz_120 | 165 | units | implemented | - Clarityne 10mg hộp 1 vỉ x 10 viên: 1 hộp = 10 viên |
| biz_120 | 166 | units | implemented | - Zyrtec 10mg hộp 1 vỉ x 10 viên: 1 hộp = 10 viên |
| biz_120 | 167 | units | implemented | - Telfast HD 180mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 168 | units | implemented | - Telfast HD 180mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 169 | units | implemented | - Hagifen 400mg DHG hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 170 | units | implemented | - Hagifen 400mg DHG hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 171 | units | implemented | - Enervon hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 172 | units | implemented | - Enervon hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 173 | units | implemented | - Savi Losartan 50mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 174 | units | implemented | - Savi Losartan 50mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 175 | units | implemented | - Air-X 80mg viên nhai hộp 10 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 176 | units | implemented | - Air-X 80mg viên nhai hộp 10 vỉ x 10 viên: 1 hộp = 100 viên |
| biz_120 | 177 | units | implemented | - Biosubtyl-II hộp 25 gói: 1 hộp = 25 gói |
| biz_120 | 178 | units | implemented | - Berocca Performance viên sủi tuýp 10 viên: 1 tuýp = 10 viên |
| biz_120 | 179 | units | implemented | - Prednisolon 5mg Boston chai 500 viên: 1 chai = 500 viên |
| biz_120 | 180 | units | implemented | - Bio-acimin Gold men vi sinh hộp 30 gói: 1 hộp = 30 gói |
| biz_120 | 181 | units | implemented | - Boganic Traphaco hộp 5 vỉ x 20 viên: 1 vỉ = 20 viên |
| biz_120 | 182 | units | implemented | - Boganic Traphaco hộp 5 vỉ x 20 viên: 1 hộp = 100 viên |
| biz_120 | 183 | units | implemented | - Calcium Corbière Extra 10ml hộp 30 ống: 1 hộp = 30 ống |
| biz_120 | 184 | units | implemented | - Bisolvon 8mg hộp 3 vỉ x 10 viên: 1 vỉ = 10 viên |
| biz_120 | 185 | units | implemented | - Bisolvon 8mg hộp 3 vỉ x 10 viên: 1 hộp = 30 viên |
| biz_120 | 186 | units | implemented | - Augmentin 625mg hộp 2 vỉ x 7 viên: 1 vỉ = 7 viên |
| biz_120 | 187 | units | implemented | - Augmentin 625mg hộp 2 vỉ x 7 viên: 1 hộp = 14 viên |
| biz_120 | 188 | units | implemented | - Enat 400 hộp 3 vỉ x 10 viên nang: 1 vỉ = 10 viên |
| biz_120 | 189 | units | implemented | - Enat 400 hộp 3 vỉ x 10 viên nang: 1 hộp = 30 viên |
| biz_120 | 190 | units | implemented | - Kẹo ngậm Bổ phế Nam Hà Candy hộp 10 vỉ x 8 viên: 1 vỉ = 8 viên |
| biz_120 | 191 | units | implemented | - Kẹo ngậm Bổ phế Nam Hà Candy hộp 10 vỉ x 8 viên: 1 hộp = 80 viên |
| biz_121 | 3 | column_mapping | mapped-or-extra | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm. |
| biz_121 | 5 | column_mapping | mapped-or-extra | Các danh sách `DanhSachQuyDoi`, `DanhSachSanPham`, `DonNhapHang`, `DonNhapHang_ChiTiet`, `DonHang_Lo`, `DanhSachThuoc` nằm chung file `DuLieuXuat.xlsx`, mỗi danh sách một sheet. |
| biz_121 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_121 | 13 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_121 | 14 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_121 | 15 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_121 | 16 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_121 | 17 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_121 | 18 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_121 | 19 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_121 | 20 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_121 | 23 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_121 | 24 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_121 | 25 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_121 | 26 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_121 | 29 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_121 | 30 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên |
| biz_121 | 31 | units | implemented | - **Đơn vị**: đơn vị cơ bản |
| biz_121 | 32 | column_mapping | mapped-or-extra | - **Loại sản phẩm**: nhóm hàng |
| biz_121 | 35 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| biz_121 | 36 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| biz_121 | 37 | column_mapping | mapped-or-extra | - **Mã nhà cung cấp**: mã nhà cung cấp |
| biz_121 | 40 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| biz_121 | 41 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_121 | 42 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| biz_121 | 43 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_121 | 44 | units | implemented | - **Số lượng nhập**: số lượng nhập (đơn vị cơ bản) |
| biz_121 | 47 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_121 | 48 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| biz_121 | 49 | units | implemented | - **Số lượng**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| biz_121 | 50 | row_kinds | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_121 | 50 | units | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_121 | 53 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_121 | 54 | column_mapping | mapped-or-extra | - **Hoạt chất**: hoạt chất (trống với thực phẩm chức năng, vật tư) |
| biz_121 | 55 | ledger_semantics | partial | - **Thuốc kê đơn**: thuốc kê đơn |
| biz_121 | 58 | dates | implemented | - Dữ liệu có đến hết 20/09/2026. |
| biz_121 | 59 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_121 | 60 | multi_value_columns | implemented | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_121 | 60 | ledger_semantics | partial | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_121 | 61 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DuLieuXuat.xlsx`. |
| biz_122 | 3 | column_mapping | mapped-or-extra | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm. |
| biz_122 | 5 | dates | implemented | File `DonHang_ChiTiet_1.xlsx`, `DonHang_ChiTiet_2026.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_122 | 19 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_122 | 20 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_122 | 21 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_122 | 22 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_122 | 23 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_122 | 24 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_122 | 25 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_122 | 26 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_122 | 27 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_122 | 30 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_122 | 31 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| biz_122 | 32 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| biz_122 | 33 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_122 | 34 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| biz_122 | 35 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| biz_122 | 36 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| biz_122 | 37 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| biz_122 | 38 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_122 | 41 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| biz_122 | 42 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| biz_122 | 43 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| biz_122 | 44 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_122 | 47 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_122 | 48 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên |
| biz_122 | 49 | units | implemented | - **Đơn vị**: đơn vị cơ bản |
| biz_122 | 50 | column_mapping | mapped-or-extra | - **Loại sản phẩm**: nhóm hàng |
| biz_122 | 53 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| biz_122 | 54 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| biz_122 | 55 | column_mapping | mapped-or-extra | - **Mã nhà cung cấp**: mã nhà cung cấp |
| biz_122 | 58 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| biz_122 | 59 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_122 | 60 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| biz_122 | 61 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| biz_122 | 62 | units | implemented | - **Số lượng nhập**: số lượng nhập (đơn vị cơ bản) |
| biz_122 | 65 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_122 | 66 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| biz_122 | 67 | units | implemented | - **Số lượng**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| biz_122 | 68 | row_kinds | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_122 | 68 | units | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_122 | 71 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_122 | 72 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| biz_122 | 73 | units | implemented | - **Số lượng**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| biz_122 | 74 | row_kinds | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_122 | 74 | units | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| biz_122 | 77 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| biz_122 | 78 | column_mapping | mapped-or-extra | - **Hoạt chất**: hoạt chất (trống với thực phẩm chức năng, vật tư) |
| biz_122 | 79 | ledger_semantics | partial | - **Thuốc kê đơn**: thuốc kê đơn |
| biz_122 | 82 | dates | implemented | - Dữ liệu có đến hết 17/07/2026. |
| biz_122 | 83 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_122 | 84 | multi_value_columns | implemented | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_122 | 84 | ledger_semantics | partial | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_122 | 85 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`. |
| biz_123 | 3 | column_mapping | mapped-or-extra | File máy POS xuất ra. |
| biz_123 | 6 | column_mapping | mapped-or-extra | - `pos.sqlite` (sqlite) |
| biz_123 | 9 | column_mapping | mapped-or-extra | `chi_nhanh`, `nhan_vien`, `khach_hang`, `nha_cung_cap`, `san_pham`, `don_vi_sp`, `phieu_nhap`, `chi_tiet_nhap`, `don_hang`, `chi_tiet_don`, `thanh_toan`, `tra_hang`, `the_kho`, `lich_su_gia`, `lo_hang`, `chi_tiet_don_lo`, `thong_tin_thuoc` |
| biz_123 | 11 | column_mapping | mapped-or-extra | Mã đơn nối `don_hang` với `chi_tiet_don`. Ngày giờ dạng text. |
| biz_123 | 14 | dates | implemented | - Dữ liệu có đến hết 28/06/2026. |
| biz_123 | 15 | units | implemented | - **Dòng hàng**: `chi_tiet_don.TriGia` là thành tiền của dòng (đã trừ giảm giá dòng); `chi_tiet_don.SLQuyDoi` là số lượng đã đổi ra đơn vị cơ bản. |
| biz_123 | 16 | column_mapping | mapped-or-extra | - **Mã tham chiếu**: `don_hang.MaCaLam` là mã ca bán hàng; `don_hang.MaKhuyenMai` là mã khuyến mãi áp cho đơn (trống: không áp); `the_kho.KieuChungTu`, `the_kho.MaChungTu` là loại và số của chứng từ gốc của dòng thẻ kho (đơn bán, phiếu nhập hoặc phiếu khách trả). |
| biz_123 | 17 | grain | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, `thanh_toan.SoTienThu` là số tiền trả lần đó; `don_hang.TongThanhToan` là số khách phải trả cho cả đơn. |
| biz_123 | 17 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, `thanh_toan.SoTienThu` là số tiền trả lần đó; `don_hang.TongThanhToan` là số khách phải trả cho cả đơn. |
| biz_123 | 18 | units | implemented | - **Giá vốn**: `chi_tiet_don.GiaVonLucBan` là giá vốn một đơn vị bán. |
| biz_123 | 19 | units | implemented | - **Tồn kho**: mỗi dòng `the_kho.TonCuoi` là tồn sau lần nhập/bán/trả đó, theo đơn vị cơ bản; tồn tại một thời điểm là tồn ở dòng cuối của sản phẩm tính đến thời điểm đó. |
| biz_123 | 20 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_123 | 21 | grain | partial | - **Nhập hàng**: `chi_tiet_nhap.DonGiaNhap` là giá nhập một đơn vị, theo đơn vị nhập của dòng; `phieu_nhap.TongGiaTriNhap` là tổng tiền của cả phiếu nhập. |
| biz_123 | 21 | units | implemented | - **Nhập hàng**: `chi_tiet_nhap.DonGiaNhap` là giá nhập một đơn vị, theo đơn vị nhập của dòng; `phieu_nhap.TongGiaTriNhap` là tổng tiền của cả phiếu nhập. |
| biz_123 | 22 | units | implemented | - **Giá bán**: `lich_su_gia.GiaBanLe` (theo đơn vị cơ bản) áp dụng từ `lich_su_gia.NgayApDung` đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu. |
| biz_123 | 22 | ledger_semantics | partial | - **Giá bán**: `lich_su_gia.GiaBanLe` (theo đơn vị cơ bản) áp dụng từ `lich_su_gia.NgayApDung` đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu. |
| biz_123 | 23 | multi_value_columns | implemented | - **Thuốc**: `thong_tin_thuoc.BanTheoDon` đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_123 | 23 | ledger_semantics | partial | - **Thuốc**: `thong_tin_thuoc.BanTheoDon` đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_123 | 24 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở bảng `don_vi_sp`. |
| biz_124 | 3 | name_joins | implemented | Chủ tiệm gửi dữ liệu từ ba nguồn: file Excel xuất từ phần mềm bán hàng (tên file bắt đầu BanHang_, mỗi danh sách một file, danh sách dài tách thành nhiều file đánh số _1, _2…), sổ chủ tiệm tự ghi trên Excel (SoTay_), và file tồn kho CSV. Các file nối với nhau qua mã hoá đơn, mã hàng; sổ tay không có mã hàng, nối qua tên hàng. Tên cột mỗi file đặt theo cách của tiệm. |
| biz_124 | 21 | dates | implemented | - Dữ liệu có đến hết 25/05/2026. |
| biz_124 | 22 | grain | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Số tiền thu** là số tiền trả lần đó; **Tong tien** là số khách phải trả cho cả đơn; **Còn nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| biz_124 | 22 | dates | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Số tiền thu** là số tiền trả lần đó; **Tong tien** là số khách phải trả cho cả đơn; **Còn nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| biz_124 | 22 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Số tiền thu** là số tiền trả lần đó; **Tong tien** là số khách phải trả cho cả đơn; **Còn nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| biz_124 | 23 | units | implemented | - **Giá vốn**: **Giá vốn lúc bán** là giá vốn một đơn vị bán. |
| biz_124 | 24 | column_mapping | mapped-or-extra | - **Sổ chi phí**: các khoản chi vận hành theo tháng (tiền **So tien**). |
| biz_124 | 25 | units | implemented | - **Tồn kho**: **Ton kho** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_124 | 25 | dates | implemented | - **Tồn kho**: **Ton kho** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_124 | 26 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| biz_124 | 27 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| biz_124 | 28 | units | implemented | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_124 | 28 | ledger_semantics | partial | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| biz_124 | 29 | multi_value_columns | implemented | - **Thuốc**: **Kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_124 | 29 | ledger_semantics | partial | - **Thuốc**: **Kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| biz_124 | 30 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `BanHang_DonViQuyDoi.xlsx`. |
| biz_125 | 3 | column_mapping | mapped-or-extra | Một file phẳng, mỗi dòng một bản ghi (một dòng hàng trong đơn). |
| biz_125 | 9 | units | implemented | - **dvt**: đơn vị tính |
| biz_125 | 10 | column_mapping | mapped-or-extra | - **Hàng bán**: tên hàng |
| biz_125 | 11 | column_mapping | mapped-or-extra | - **Khách hàng (tên)**: tên khách (Khách lẻ nếu không lưu) |
| biz_125 | 12 | units | implemented | - **Số lượng lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_125 | 13 | column_mapping | mapped-or-extra | - **Amount**: thành tiền sau giảm |
| biz_125 | 14 | column_mapping | mapped-or-extra | - **Trạng thái xử lý**: trạng thái đơn |
| biz_125 | 15 | column_mapping | mapped-or-extra | - **SL bán**: số lượng |
| biz_125 | 16 | column_mapping | mapped-or-extra | - **Ngày bán**: ngày bán |
| biz_125 | 17 | column_mapping | mapped-or-extra | - **Số phiếu**: mã đơn |
| biz_125 | 18 | column_mapping | mapped-or-extra | - **Giá 1 đv**: đơn giá |
| biz_125 | 21 | dates | implemented | - Dữ liệu có đến hết 11/05/2026. |
| biz_125 | 22 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_125 | 23 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_125 | 24 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_125 | 25 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_125 | 26 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_125 | 27 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_125 | 28 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_125 | 29 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_125 | 30 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_125 | 31 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| biz_126 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng chủ tiệm tự ghi trên Excel, một sheet: mỗi dòng một mặt hàng khách mua, không ghi mã đơn, không ghi tên khách. |
| biz_126 | 9 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_126 | 10 | column_mapping | mapped-or-extra | - **Số lượng bán**: số lượng |
| biz_126 | 11 | column_mapping | mapped-or-extra | - **Thành tiền (đ)**: thành tiền sau giảm |
| biz_126 | 12 | column_mapping | mapped-or-extra | - **Ten hang**: tên hàng |
| biz_126 | 13 | units | implemented | - **SL lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_126 | 14 | column_mapping | mapped-or-extra | - **Trạng thái đơn**: trạng thái đơn |
| biz_126 | 15 | column_mapping | mapped-or-extra | - **Ngày tháng**: ngày bán |
| biz_126 | 16 | column_mapping | mapped-or-extra | - **Price**: đơn giá |
| biz_126 | 19 | dates | implemented | - Dữ liệu có đến hết 06/06/2026. |
| biz_126 | 20 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_126 | 21 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_126 | 22 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_126 | 23 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_126 | 24 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_126 | 25 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_126 | 26 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_126 | 27 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_126 | 28 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_126 | 29 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| biz_127 | 3 | name_joins | implemented | Dữ liệu bán hàng của tiệm, gồm vài file nối với nhau qua mã. |
| biz_127 | 13 | ledger_semantics | partial | - **Còn nợ**: còn nợ |
| biz_127 | 14 | column_mapping | mapped-or-extra | - **Diễn giải**: cột trống, không có dữ liệu |
| biz_127 | 15 | grain | implemented | - **Tổng đơn**: tổng tiền đơn |
| biz_127 | 16 | column_mapping | mapped-or-extra | - **Loại bán**: kênh bán |
| biz_127 | 17 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_127 | 18 | column_mapping | mapped-or-extra | - **Mã chứng từ**: mã đơn |
| biz_127 | 19 | column_mapping | mapped-or-extra | - **Customer ID**: mã khách (trống nếu khách lẻ) |
| biz_127 | 20 | column_mapping | mapped-or-extra | - **Khách trả**: đã thanh toán |
| biz_127 | 21 | column_mapping | mapped-or-extra | - **Trả bằng**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| biz_127 | 22 | column_mapping | mapped-or-extra | - **Tình trạng**: trạng thái đơn |
| biz_127 | 25 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_127 | 26 | column_mapping | mapped-or-extra | - **SoLuong**: số lượng |
| biz_127 | 27 | column_mapping | mapped-or-extra | - **No.**: số thứ tự dòng trong đơn |
| biz_127 | 28 | units | implemented | - **DVT**: đơn vị tính |
| biz_127 | 29 | column_mapping | mapped-or-extra | - **Amount**: thành tiền sau giảm |
| biz_127 | 30 | units | implemented | - **Số lượng lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_127 | 31 | column_mapping | mapped-or-extra | - **Mã mặt hàng**: mã hàng |
| biz_127 | 32 | column_mapping | mapped-or-extra | - **Đơn giá (đ)**: đơn giá |
| biz_127 | 35 | column_mapping | mapped-or-extra | - **Giá niêm yết**: giá bán hiện tại |
| biz_127 | 36 | column_mapping | mapped-or-extra | - **Danh mục**: nhóm hàng |
| biz_127 | 37 | column_mapping | mapped-or-extra | - **Mã sản phẩm bán**: mã hàng |
| biz_127 | 38 | column_mapping | mapped-or-extra | - **Tên SP**: tên |
| biz_127 | 39 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| biz_127 | 42 | column_mapping | mapped-or-extra | - **Di động**: số điện thoại |
| biz_127 | 43 | column_mapping | mapped-or-extra | - **Mã KH**: mã khách |
| biz_127 | 44 | column_mapping | mapped-or-extra | - **Khách hàng (tên)**: tên |
| biz_127 | 47 | column_mapping | mapped-or-extra | - **Số CT**: mã đơn |
| biz_127 | 48 | column_mapping | mapped-or-extra | - **Ngày thu**: thời điểm thu |
| biz_127 | 49 | column_mapping | mapped-or-extra | - **Mã GD**: mã phiếu thu |
| biz_127 | 50 | column_mapping | mapped-or-extra | - **Giá trị**: số tiền |
| biz_127 | 51 | column_mapping | mapped-or-extra | - **HTTT**: hình thức thanh toán |
| biz_127 | 54 | dates | implemented | - Dữ liệu có đến hết 28/07/2026. |
| biz_127 | 55 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng đơn** là số khách phải trả cho cả đơn. |
| biz_127 | 55 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Giá trị** là số tiền trả lần đó; **Tổng đơn** là số khách phải trả cho cả đơn. |
| biz_127 | 56 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_127 | 57 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_127 | 58 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_127 | 59 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_127 | 60 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_127 | 61 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_127 | 62 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_127 | 63 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_127 | 64 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_127 | 65 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| biz_128 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_128 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng, mỗi danh sách một file (danh sách dài tách thành nhiều file, tên thêm đuôi _1, _2… hoặc đuôi năm _2025, _2026…), nối với nhau qua mã. Ngày dạng dd/mm/yyyy. |
| biz_128 | 5 | dates | implemented | File `DanhSachHoaDon.xlsx` chia mỗi tháng một sheet, tên sheet ghi tháng và năm. |
| biz_128 | 18 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_128 | 19 | column_mapping | mapped-or-extra | - **Thời gian**: ngày bán |
| biz_128 | 20 | column_mapping | mapped-or-extra | - **Mã KH**: mã khách (trống nếu khách lẻ) |
| biz_128 | 21 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| biz_128 | 22 | column_mapping | mapped-or-extra | - **Tổng tiền hàng**: tổng tiền hàng của đơn (cộng thành tiền các dòng), trước giảm giá của đơn |
| biz_128 | 23 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_128 | 24 | column_mapping | mapped-or-extra | - **Khách đã trả**: đã thanh toán |
| biz_128 | 25 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_128 | 26 | column_mapping | mapped-or-extra | - **Thời gian tạo**: thời điểm đặt đơn (ngày giờ) |
| biz_128 | 27 | grain | implemented | - **Tổng sau giảm giá**: tổng tiền đơn |
| biz_128 | 28 | ledger_semantics | partial | - **Còn nợ**: còn nợ |
| biz_128 | 31 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_128 | 32 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_128 | 33 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_128 | 34 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_128 | 35 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_128 | 36 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_128 | 37 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_128 | 38 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_128 | 39 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong đơn |
| biz_128 | 42 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_128 | 43 | column_mapping | mapped-or-extra | - **Tên hàng**: tên |
| biz_128 | 44 | column_mapping | mapped-or-extra | - **Nhóm hàng(3 Cấp)**: nhóm hàng |
| biz_128 | 45 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| biz_128 | 46 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_128 | 47 | column_mapping | mapped-or-extra | - **Thời gian tạo**: ngày tạo mặt hàng trên phần mềm |
| biz_128 | 50 | column_mapping | mapped-or-extra | - **Mã khách hàng**: mã khách |
| biz_128 | 51 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên |
| biz_128 | 52 | column_mapping | mapped-or-extra | - **Điện thoại**: số điện thoại |
| biz_128 | 53 | column_mapping | mapped-or-extra | - **Nhóm khách hàng**: nhóm khách |
| biz_128 | 54 | column_mapping | mapped-or-extra | - **Địa chỉ**: địa chỉ |
| biz_128 | 55 | column_mapping | mapped-or-extra | - **Giới tính**: cột trống, không có dữ liệu |
| biz_128 | 58 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_128 | 59 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| biz_128 | 60 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| biz_128 | 61 | units | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_128 | 61 | dates | implemented | - **Tồn cuối kỳ**: tồn kho (đơn vị cơ bản) |
| biz_128 | 64 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_128 | 65 | column_mapping | mapped-or-extra | - **Thời gian**: ngày nhập |
| biz_128 | 66 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| biz_128 | 67 | column_mapping | mapped-or-extra | - **Cần trả NCC**: tổng tiền phiếu nhập |
| biz_128 | 68 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái phiếu nhập |
| biz_128 | 69 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| biz_128 | 72 | column_mapping | mapped-or-extra | - **Mã nhập hàng**: mã phiếu nhập |
| biz_128 | 73 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| biz_128 | 74 | column_mapping | mapped-or-extra | - **Mã hàng**: mã hàng |
| biz_128 | 75 | units | implemented | - **ĐVT**: đơn vị tính |
| biz_128 | 76 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_128 | 77 | units | implemented | - **Đơn giá**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| biz_128 | 80 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| biz_128 | 81 | column_mapping | mapped-or-extra | - **Phòng/Bàn**: bàn |
| biz_128 | 82 | column_mapping | mapped-or-extra | - **Khu vực**: khu vực của bàn |
| biz_128 | 83 | column_mapping | mapped-or-extra | - **Số khách**: số khách của đơn |
| biz_128 | 86 | dates | implemented | - Dữ liệu có đến hết 07/09/2026. |
| biz_128 | 87 | dates | implemented | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_128 | 87 | ledger_semantics | partial | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| biz_128 | 88 | units | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_128 | 88 | dates | implemented | - **Tồn kho**: **Tồn cuối kỳ** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| biz_128 | 89 | grain | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Phòng/Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| biz_128 | 89 | ledger_semantics | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Phòng/Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| biz_128 | 90 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_128 | 91 | grain | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_128 | 91 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Cần trả NCC** là tổng tiền của cả phiếu nhập. |
| biz_128 | 92 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_128 | 93 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_128 | 94 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_128 | 95 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_128 | 96 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_128 | 97 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_128 | 98 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_128 | 99 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_128 | 100 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| biz_129 | 3 | name_joins | implemented | Dữ liệu bán hàng của tiệm, gồm vài file nối với nhau qua mã. |
| biz_129 | 13 | column_mapping | mapped-or-extra | - **Hình thức thanh toán**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| biz_129 | 14 | ledger_semantics | partial | - **Dư nợ**: còn nợ |
| biz_129 | 15 | column_mapping | mapped-or-extra | - **Thanh toán**: đã thanh toán |
| biz_129 | 16 | column_mapping | mapped-or-extra | - **Tình trạng đơn**: trạng thái đơn |
| biz_129 | 17 | column_mapping | mapped-or-extra | - **Số phiếu**: mã đơn |
| biz_129 | 18 | column_mapping | mapped-or-extra | - **Mã khách mua**: mã khách (trống nếu khách lẻ) |
| biz_129 | 19 | grain | implemented | - **Phải thu**: tổng tiền đơn |
| biz_129 | 20 | column_mapping | mapped-or-extra | - **Ngày bán**: ngày bán |
| biz_129 | 23 | column_mapping | mapped-or-extra | - **Tiền bán**: thành tiền sau giảm |
| biz_129 | 24 | column_mapping | mapped-or-extra | - **TT dòng**: số thứ tự dòng trong đơn |
| biz_129 | 25 | column_mapping | mapped-or-extra | - **S.L**: số lượng |
| biz_129 | 26 | column_mapping | mapped-or-extra | - **Mã hàng bán**: mã hàng |
| biz_129 | 27 | units | implemented | - **Quy ra ĐV lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| biz_129 | 28 | column_mapping | mapped-or-extra | - **Số CT**: mã đơn |
| biz_129 | 29 | column_mapping | mapped-or-extra | - **Giảm giá**: giảm giá |
| biz_129 | 30 | column_mapping | mapped-or-extra | - **Giá 1 đv**: đơn giá |
| biz_129 | 31 | units | implemented | - **ĐV tính**: đơn vị tính |
| biz_129 | 34 | column_mapping | mapped-or-extra | - **Giá hiện tại**: giá bán hiện tại |
| biz_129 | 35 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_129 | 36 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên |
| biz_129 | 37 | column_mapping | mapped-or-extra | - **Nhom hang**: nhóm hàng |
| biz_129 | 38 | column_mapping | mapped-or-extra | - **Mã HH**: mã hàng |
| biz_129 | 41 | column_mapping | mapped-or-extra | - **Nhóm**: nhóm khách |
| biz_129 | 42 | column_mapping | mapped-or-extra | - **KH**: tên |
| biz_129 | 43 | column_mapping | mapped-or-extra | - **Số điện thoại**: số điện thoại |
| biz_129 | 44 | column_mapping | mapped-or-extra | - **Mã khách lẻ/sỉ**: mã khách |
| biz_129 | 47 | column_mapping | mapped-or-extra | - **Mã GD**: mã phiếu thu |
| biz_129 | 48 | column_mapping | mapped-or-extra | - **PTTT**: hình thức thanh toán |
| biz_129 | 49 | column_mapping | mapped-or-extra | - **Tiền**: số tiền |
| biz_129 | 50 | column_mapping | mapped-or-extra | - **Mã giao dịch**: mã đơn |
| biz_129 | 51 | column_mapping | mapped-or-extra | - **Thời điểm**: thời điểm thu |
| biz_129 | 54 | dates | implemented | - Dữ liệu có đến hết 14/08/2026. |
| biz_129 | 55 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền** là số tiền trả lần đó; **Phải thu** là số khách phải trả cho cả đơn. |
| biz_129 | 55 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền** là số tiền trả lần đó; **Phải thu** là số khách phải trả cho cả đơn. |
| biz_129 | 56 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_129 | 57 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_129 | 58 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_129 | 59 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_129 | 60 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_129 | 61 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_129 | 62 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_129 | 63 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_129 | 64 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_129 | 65 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| biz_130 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng. |
| biz_130 | 11 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_130 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_130 | 13 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_130 | 14 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_130 | 15 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_130 | 16 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_130 | 17 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_130 | 18 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_130 | 19 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_130 | 22 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| biz_130 | 23 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| biz_130 | 24 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| biz_130 | 25 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| biz_130 | 26 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| biz_130 | 27 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| biz_130 | 28 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| biz_130 | 29 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| biz_130 | 30 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| biz_130 | 33 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| biz_130 | 34 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| biz_130 | 35 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| biz_130 | 36 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| biz_130 | 37 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| biz_130 | 40 | dates | implemented | - Dữ liệu có đến hết 29/08/2026. |
| biz_130 | 41 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| biz_130 | 42 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| biz_130 | 43 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| biz_130 | 44 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| biz_130 | 45 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| biz_130 | 46 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| biz_130 | 47 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| biz_130 | 48 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| biz_130 | 49 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| biz_130 | 50 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| dev_001 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng. Sổ chi tiết bán hàng: mỗi dòng một dòng hàng, thông tin đơn lặp lại ở mọi dòng. |
| dev_001 | 10 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| dev_001 | 11 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| dev_001 | 12 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên hàng |
| dev_001 | 13 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| dev_001 | 14 | column_mapping | mapped-or-extra | - **Số lượng**: số lượng |
| dev_001 | 15 | column_mapping | mapped-or-extra | - **Đơn giá**: đơn giá |
| dev_001 | 16 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| dev_001 | 17 | column_mapping | mapped-or-extra | - **Trạng thái**: trạng thái đơn |
| dev_001 | 18 | units | implemented | - **Số lượng quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| dev_001 | 19 | column_mapping | mapped-or-extra | - **Khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| dev_001 | 22 | column_mapping | mapped-or-extra | - **Mã hàng hóa**: mã hàng |
| dev_001 | 23 | column_mapping | mapped-or-extra | - **Tên hàng hóa**: tên |
| dev_001 | 24 | column_mapping | mapped-or-extra | - **Nhóm hàng hóa**: nhóm hàng |
| dev_001 | 25 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| dev_001 | 26 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| dev_001 | 27 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| dev_001 | 30 | dates | implemented | - Dữ liệu có đến hết 08/07/2026. |
| dev_001 | 31 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| dev_001 | 32 | units | implemented | - Coca Cola 330ml: 1 lốc = 6 lon |
| dev_001 | 33 | units | implemented | - Coca Cola 330ml: 1 thùng = 24 lon |
| dev_001 | 34 | units | implemented | - Pepsi 330ml: 1 lốc = 6 lon |
| dev_001 | 35 | units | implemented | - Pepsi 330ml: 1 thùng = 24 lon |
| dev_001 | 36 | units | implemented | - Sting dâu 330ml: 1 lốc = 6 chai |
| dev_001 | 37 | units | implemented | - Sting dâu 330ml: 1 thùng = 24 chai |
| dev_001 | 38 | units | implemented | - Red Bull 250ml: 1 lốc = 6 lon |
| dev_001 | 39 | units | implemented | - Red Bull 250ml: 1 thùng = 24 lon |
| dev_001 | 40 | units | implemented | - Trà xanh 0 độ 455ml: 1 lốc = 6 chai |
| dev_001 | 41 | units | implemented | - Trà xanh 0 độ 455ml: 1 thùng = 24 chai |
| dev_001 | 42 | units | implemented | - Nước suối Aquafina 500ml: 1 lốc = 6 chai |
| dev_001 | 43 | units | implemented | - Nước suối Aquafina 500ml: 1 thùng = 24 chai |
| dev_001 | 44 | units | implemented | - Nước suối Lavie 1.5L: 1 lốc = 6 chai |
| dev_001 | 45 | units | implemented | - Nước suối Lavie 1.5L: 1 thùng = 12 chai |
| dev_001 | 46 | units | implemented | - Bia Tiger 330ml: 1 lốc = 6 lon |
| dev_001 | 47 | units | implemented | - Bia Tiger 330ml: 1 thùng = 24 lon |
| dev_001 | 48 | units | implemented | - Bia Sài Gòn Special 330ml: 1 lốc = 6 lon |
| dev_001 | 49 | units | implemented | - Bia Sài Gòn Special 330ml: 1 thùng = 24 lon |
| dev_001 | 50 | units | implemented | - Bia Heineken 330ml: 1 lốc = 6 lon |
| dev_001 | 51 | units | implemented | - Bia Heineken 330ml: 1 thùng = 24 lon |
| dev_001 | 52 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 lốc = 4 hộp |
| dev_001 | 53 | units | implemented | - Sữa tươi Vinamilk 180ml: 1 thùng = 48 hộp |
| dev_001 | 54 | units | implemented | - Sữa TH true MILK 180ml: 1 lốc = 4 hộp |
| dev_001 | 55 | units | implemented | - Sữa TH true MILK 180ml: 1 thùng = 48 hộp |
| dev_001 | 56 | units | implemented | - Sữa đặc Ông Thọ 380g: 1 thùng = 48 hộp |
| dev_001 | 57 | units | implemented | - Sữa chua Vinamilk có đường: 1 lốc = 4 hộp |
| dev_001 | 58 | units | implemented | - Sữa chua Vinamilk có đường: 1 thùng = 48 hộp |
| dev_001 | 59 | units | implemented | - Yakult 65ml: 1 lốc = 5 chai |
| dev_001 | 60 | units | implemented | - Yakult 65ml: 1 thùng = 50 chai |
| dev_001 | 61 | units | implemented | - Mì Hảo Hảo tôm chua cay: 1 thùng = 30 gói |
| dev_001 | 62 | units | implemented | - Mì Omachi sườn hầm: 1 thùng = 30 gói |
| dev_001 | 63 | units | implemented | - Mì 3 Miền tôm hùm: 1 thùng = 30 gói |
| dev_001 | 64 | units | implemented | - Phở Vifon bò: 1 thùng = 30 gói |
| dev_001 | 65 | units | implemented | - Gạo ST25: 1 bao = 5 kg |
| dev_001 | 66 | units | implemented | - Gạo ST25: 1 bao 25kg = 25 kg |
| dev_001 | 67 | units | implemented | - Gạo thơm Jasmine: 1 bao = 5 kg |
| dev_001 | 68 | units | implemented | - Gạo thơm Jasmine: 1 bao 25kg = 25 kg |
| dev_001 | 69 | units | implemented | - Đường Biên Hòa 1kg: 1 thùng = 12 gói |
| dev_001 | 70 | units | implemented | - Muối I-ốt 500g: 1 thùng = 20 gói |
| dev_001 | 71 | units | implemented | - Bột ngọt Ajinomoto 400g: 1 thùng = 20 gói |
| dev_001 | 72 | units | implemented | - Hạt nêm Knorr 400g: 1 thùng = 20 gói |
| dev_001 | 73 | units | implemented | - Nước mắm Nam Ngư 750ml: 1 thùng = 12 chai |
| dev_001 | 74 | units | implemented | - Nước tương Maggi 700ml: 1 thùng = 12 chai |
| dev_001 | 75 | units | implemented | - Dầu ăn Tường An 1L: 1 thùng = 12 chai |
| dev_001 | 76 | units | implemented | - Dầu ăn Simply 2L: 1 thùng = 6 chai |
| dev_001 | 77 | units | implemented | - Tương ớt Chinsu 250g: 1 thùng = 24 chai |
| dev_001 | 78 | units | implemented | - Trứng gà so: 1 vỉ = 10 quả |
| dev_001 | 79 | units | implemented | - Trứng gà so: 1 hộp 30 = 30 quả |
| dev_001 | 80 | units | implemented | - Xúc xích Vissan 5 cây: 1 thùng = 20 gói |
| dev_001 | 81 | units | implemented | - Cá hộp 3 Cô Gái 155g: 1 lốc = 10 hộp |
| dev_001 | 82 | units | implemented | - Đậu phộng rang muối 200g: 1 thùng = 20 gói |
| dev_001 | 83 | units | implemented | - Snack Oishi tôm cay 40g: 1 thùng = 50 gói |
| dev_001 | 84 | units | implemented | - Snack Lay's vị tự nhiên 56g: 1 thùng = 32 gói |
| dev_001 | 85 | units | implemented | - Bánh Oreo 133g: 1 lốc = 12 gói |
| dev_001 | 86 | units | implemented | - Bánh Chocopie 12 cái: 1 thùng = 8 hộp |
| dev_001 | 87 | units | implemented | - Bánh quy Cosy 200g: 1 thùng = 20 gói |
| dev_001 | 88 | units | implemented | - Kẹo Alpenliebe 100g: 1 thùng = 40 gói |
| dev_001 | 89 | units | implemented | - Kẹo cao su Doublemint: 1 lốc = 20 vỉ |
| dev_001 | 90 | units | implemented | - Hạt hướng dương 200g: 1 thùng = 20 gói |
| dev_001 | 91 | units | implemented | - Bột giặt OMO 3kg: 1 thùng = 4 gói |
| dev_001 | 92 | units | implemented | - Nước giặt Ariel 3.2L: 1 thùng = 4 chai |
| dev_001 | 93 | units | implemented | - Nước rửa chén Sunlight 750g: 1 thùng = 12 chai |
| dev_001 | 94 | units | implemented | - Nước lau sàn Sunlight 1L: 1 thùng = 12 chai |
| dev_001 | 95 | units | implemented | - Kem đánh răng P/S 180g: 1 thùng = 36 hộp |
| dev_001 | 96 | units | implemented | - Bàn chải Colgate: 1 lốc = 12 cái |
| dev_001 | 97 | units | implemented | - Dầu gội Clear 630g: 1 thùng = 6 chai |
| dev_001 | 98 | units | implemented | - Sữa tắm Lifebuoy 850g: 1 thùng = 6 chai |
| dev_001 | 99 | units | implemented | - Xà bông Lifebuoy 90g: 1 lốc = 6 cục |
| dev_001 | 100 | units | implemented | - Xà bông Lifebuoy 90g: 1 thùng = 72 cục |
| dev_001 | 101 | units | implemented | - Giấy vệ sinh Pulppy 10 cuộn: 1 thùng = 6 lốc |
| dev_001 | 102 | units | implemented | - Khăn giấy Tempo 10 gói: 1 thùng = 12 lốc |
| dev_001 | 103 | units | implemented | - Băng vệ sinh Diana 8 miếng: 1 thùng = 48 gói |
| dev_001 | 104 | units | implemented | - Tã Bobby M 32 miếng: 1 thùng = 4 gói |
| dev_001 | 105 | units | implemented | - Thuốc lá Vinataba: 1 cây = 10 gói |
| dev_001 | 106 | units | implemented | - Thuốc lá Jet: 1 cây = 10 gói |
| dev_001 | 107 | units | implemented | - Pin Panasonic AA: 1 hộp = 12 vỉ |
| dev_001 | 108 | units | implemented | - Nhang Quảng Trí bó: 1 thùng = 20 bó |
| dev_002 | 3 | grain | partial | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| dev_002 | 3 | name_joins | implemented | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| dev_002 | 3 | dates | implemented | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm, thông tin đơn lặp lại ở mọi dòng của đơn; file này không có mã sản phẩm, nối với các danh sách sản phẩm qua tên sản phẩm. Ngày dạng dd/mm/yyyy. |
| dev_002 | 5 | column_mapping | mapped-or-extra | Dữ liệu bán hàng xuất theo tháng, mỗi tháng một file (tách theo tháng, không theo năm): từ `BanHang_T1_2025.xlsx` đến `BanHang_T5_2026.xlsx` (17 file), các tháng cùng cột; mỗi file có sheet `DonHang_ChiTiet`. |
| dev_002 | 12 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| dev_002 | 13 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| dev_002 | 14 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| dev_002 | 15 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| dev_002 | 16 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| dev_002 | 17 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| dev_002 | 18 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| dev_002 | 19 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| dev_002 | 20 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| dev_002 | 23 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| dev_002 | 24 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| dev_002 | 25 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| dev_002 | 26 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| dev_002 | 29 | dates | implemented | - Dữ liệu có đến hết 24/05/2026. |
| dev_002 | 30 | multi_value_columns | partial | - **Topping**: topping có thể ghi chung ô với món ở cột **Tên sản phẩm**, nối bằng " + ", tên topping không kèm chữ "Topping"; số đứng trước tên topping là số phần (không ghi số là 1 phần), tiền topping ghi trong ngoặc và đã cộng vào **Tổng tiền** của dòng đó. Số lượng, giá và đơn vị của dòng là của món. |
| dev_002 | 30 | units | implemented | - **Topping**: topping có thể ghi chung ô với món ở cột **Tên sản phẩm**, nối bằng " + ", tên topping không kèm chữ "Topping"; số đứng trước tên topping là số phần (không ghi số là 1 phần), tiền topping ghi trong ngoặc và đã cộng vào **Tổng tiền** của dòng đó. Số lượng, giá và đơn vị của dòng là của món. |
| dev_002 | 31 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`. |
| dev_003 | 3 | name_joins | implemented | Chủ tiệm gửi dữ liệu từ bốn nguồn: file Excel xuất từ phần mềm bán hàng (tên file bắt đầu BanHang_), sổ chủ tiệm tự ghi trên Excel (SoTay_), file tồn kho CSV, và báo cáo tiền mặt theo ca. Các file nối với nhau qua mã hoá đơn, mã hàng; sổ tay không có mã hàng, nối qua tên hàng. Tên cột mỗi file đặt theo cách của tiệm. |
| dev_003 | 5 | grain | partial | Hóa đơn và chi tiết hóa đơn gộp chung sheet `BanHang`: mỗi dòng là một dòng hàng, thông tin hóa đơn lặp lại trên mọi dòng của cùng hóa đơn. Cột **SĐT** lấy theo danh sách khách hàng. Sheet bán hàng dài quá một file nên tách theo năm, mỗi năm một file. File và sheet: `BanHang_TongHop_2025.xlsx`: sheet `BanHang`, `BanHang_HangHoa`, `BanHang_KhachHang`, `BanHang_DonViQuyDoi`, `BanHang_LichSuGia`; `BanHang_TongHop_2026.xlsx`: sheet `BanHang`. Danh sách không có trong các file này nằm ở file riêng: `BanHang_PhieuThu.xlsx`, `SoTay_NhapHang.xlsx`, `SoTay_ChiPhi.xlsx`, `ton_kho.csv`. |
| dev_003 | 14 | column_mapping | mapped-or-extra | - `BaoCaoCa.xlsx` (xlsx): báo cáo tiền mặt thu trong từng ca, mỗi ca một dòng: ngày, ca, mã nhân viên đứng ca, tiền mặt khách trả trong ca (gồm tiền trả nợ), tiền mặt trả lại khách trả hàng, tiền mặt ròng của ca (tiền mặt thu trừ tiền mặt hoàn khách; không gồm các khoản chi của cửa hàng). |
| dev_003 | 17 | dates | implemented | - Dữ liệu có đến hết 21/08/2026. |
| dev_003 | 18 | grain | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền thu** là số tiền trả lần đó; **Tổng thanh toán** là số khách phải trả cho cả đơn; **Công nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| dev_003 | 18 | dates | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền thu** là số tiền trả lần đó; **Tổng thanh toán** là số khách phải trả cho cả đơn; **Công nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| dev_003 | 18 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **Tiền thu** là số tiền trả lần đó; **Tổng thanh toán** là số khách phải trả cho cả đơn; **Công nợ** là số tiền của đơn chưa thu, tính đến hết ngày cuối dữ liệu. |
| dev_003 | 19 | units | implemented | - **Giá vốn**: **Giá vốn lúc bán** là giá vốn một đơn vị bán. |
| dev_003 | 20 | column_mapping | mapped-or-extra | - **Sổ chi phí**: các khoản chi vận hành theo tháng (tiền **Tiền chi**). |
| dev_003 | 21 | units | implemented | - **Tồn kho**: **Ton kho** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_003 | 21 | dates | implemented | - **Tồn kho**: **Ton kho** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_003 | 22 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| dev_003 | 23 | units | implemented | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| dev_003 | 23 | ledger_semantics | partial | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| dev_003 | 24 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `BanHang_TongHop_2025.xlsx`. |
| dev_004 | 3 | column_mapping | mapped-or-extra | Sổ bán hàng ghi tay chuyển sang Excel, mỗi tháng một sheet. |
| dev_004 | 15 | column_mapping | mapped-or-extra | - **Khách hàng (tên)**: tên khách (Khách lẻ nếu không lưu) |
| dev_004 | 16 | row_kinds | partial | - **Giờ**: giờ đặt đơn (dòng trả hàng: lúc trả) |
| dev_004 | 17 | column_mapping | mapped-or-extra | - **Thời gian**: ngày bán |
| dev_004 | 18 | column_mapping | mapped-or-extra | - **Ma don**: mã đơn |
| dev_004 | 19 | column_mapping | mapped-or-extra | - **SL bán**: số lượng |
| dev_004 | 20 | units | implemented | - **dvt**: đơn vị tính |
| dev_004 | 21 | column_mapping | mapped-or-extra | - **Hàng bán**: tên hàng |
| dev_004 | 22 | column_mapping | mapped-or-extra | - **Trạng thái xử lý**: trạng thái đơn |
| dev_004 | 23 | column_mapping | mapped-or-extra | - **Giá 1 đv**: đơn giá |
| dev_004 | 24 | column_mapping | mapped-or-extra | - **Amount**: thành tiền sau giảm |
| dev_004 | 25 | grain | partial | - **Tổng phiếu**: tổng tiền của cả phiếu |
| dev_004 | 28 | units | implemented | - **Hàng**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| dev_004 | 29 | units | implemented | - **Hệ số**: hệ số: số đơn vị cơ bản trong 1 đơn vị lớn |
| dev_004 | 30 | units | implemented | - **ĐV gốc**: đơn vị cơ bản |
| dev_004 | 31 | units | implemented | - **Loại ĐV**: đơn vị lớn (thùng, hộp, tấn...) |
| dev_004 | 34 | units | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| dev_004 | 34 | dates | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| dev_004 | 35 | units | implemented | - **ĐV gốc**: đơn vị cơ bản |
| dev_004 | 36 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| dev_004 | 39 | units | implemented | - **Số lượng giao**: số lượng đã đổi ra đơn vị cơ bản |
| dev_004 | 40 | column_mapping | mapped-or-extra | - **Biển số xe**: biển số xe |
| dev_004 | 41 | column_mapping | mapped-or-extra | - **Lượt giao**: đợt giao (1, 2, 3) |
| dev_004 | 42 | column_mapping | mapped-or-extra | - **Số đơn**: mã đơn |
| dev_004 | 43 | column_mapping | mapped-or-extra | - **Thời gian giao**: ngày giao |
| dev_004 | 44 | column_mapping | mapped-or-extra | - **Hàng hóa**: tên hàng |
| dev_004 | 45 | column_mapping | mapped-or-extra | - **Lái xe**: tài xế |
| dev_004 | 46 | units | implemented | - **ĐV gốc**: đơn vị cơ bản |
| dev_004 | 49 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| dev_004 | 50 | column_mapping | mapped-or-extra | - **Kỳ hạn**: số ngày được nợ |
| dev_004 | 51 | column_mapping | mapped-or-extra | - **Ngày phải trả**: hạn thanh toán |
| dev_004 | 54 | column_mapping | mapped-or-extra | - **Product**: tên hàng |
| dev_004 | 55 | units | implemented | - **ĐVT**: đơn vị nhập |
| dev_004 | 56 | column_mapping | mapped-or-extra | - **Số phiếu**: mã phiếu nhập |
| dev_004 | 57 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| dev_004 | 58 | column_mapping | mapped-or-extra | - **Nhà cung cấp**: nhà cung cấp |
| dev_004 | 59 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| dev_004 | 60 | units | implemented | - **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| dev_004 | 61 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| dev_004 | 62 | column_mapping | mapped-or-extra | - **SL nhập**: số lượng nhập |
| dev_004 | 65 | column_mapping | mapped-or-extra | - **Giá cũ**: giá trước lần đổi (trống ở dòng đầu mỗi mặt hàng) |
| dev_004 | 66 | column_mapping | mapped-or-extra | - **Ngày áp dụng**: ngày bắt đầu áp dụng giá |
| dev_004 | 67 | units | implemented | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| dev_004 | 67 | ledger_semantics | partial | - **Giá mới**: giá bán áp dụng từ ngày đó (đơn vị cơ bản) |
| dev_004 | 68 | column_mapping | mapped-or-extra | - **Diễn giải**: tên hàng |
| dev_004 | 71 | dates | implemented | - Dữ liệu có đến hết 10/06/2026. |
| dev_004 | 72 | row_kinds | implemented | - **Trả hàng**: hàng trả ghi số lượng âm, cùng mã đơn với đơn đã bán: đơn có dòng số lượng âm là đơn có trả hàng. |
| dev_004 | 73 | units | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_004 | 73 | dates | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_004 | 74 | column_mapping | mapped-or-extra | - **Hạn thanh toán**: chỉ đơn bán nợ có hạn. **Ngày phải trả** là ngày khách phải trả hết đơn; **Kỳ hạn** là số ngày được nợ, tính từ ngày đặt. |
| dev_004 | 75 | units | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lượt giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| dev_004 | 75 | dates | implemented | - **Giao hàng**: đơn không huỷ có ít nhất một mặt hàng nhóm cát đá, gạch, sắt thép, xi măng thì được giao tận nơi mọi mặt hàng của đơn, 1–3 đợt (**Lượt giao**); đơn khác khách tự chở, không có trong sổ giao; đơn đặt mấy ngày cuối dữ liệu có thể chưa giao. **Số lượng giao** tính theo đơn vị cơ bản. |
| dev_004 | 76 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| dev_004 | 77 | units | implemented | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| dev_004 | 77 | ledger_semantics | partial | - **Giá bán**: **Giá mới** (theo đơn vị cơ bản) áp dụng từ **Ngày áp dụng** đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu (**Giá cũ** trống). |
| dev_004 | 78 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhMuc.xlsx`. |
| dev_004 | 79 | units | implemented | - **Hàng theo bó**: Ống PVC Bình Minh D32 cây 4m, Ống PVC Bình Minh D50 cây 4m, Ống PVC Bình Minh D90 cây 4m bán theo bó, 1 bó = 10 cây; khách lấy nguyên bó thì sổ ghi số bó. |
| dev_005 | 3 | column_mapping | mapped-or-extra | File Excel xuất từ phần mềm bán hàng. File đơn hàng mỗi dòng một sản phẩm. |
| dev_005 | 5 | column_mapping | mapped-or-extra | Dữ liệu bán hàng xuất theo tháng, mỗi tháng một file (tách theo tháng, không theo năm): từ `BanHang_Thang01_2025.xlsx` đến `BanHang_Thang05_2026.xlsx` (17 file), các tháng cùng cột; mỗi file có sheet `DonHang_ChiTiet`. |
| dev_005 | 17 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| dev_005 | 18 | column_mapping | mapped-or-extra | - **Ngày đặt hàng**: ngày bán |
| dev_005 | 19 | column_mapping | mapped-or-extra | - **Trạng thái đơn hàng**: trạng thái đơn |
| dev_005 | 20 | column_mapping | mapped-or-extra | - **Tên khách hàng**: tên khách (Khách lẻ nếu không lưu) |
| dev_005 | 21 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên hàng |
| dev_005 | 22 | column_mapping | mapped-or-extra | - **Số lượng sản phẩm**: số lượng |
| dev_005 | 23 | column_mapping | mapped-or-extra | - **Giá sản phẩm**: đơn giá |
| dev_005 | 24 | column_mapping | mapped-or-extra | - **Tổng tiền**: thành tiền sau giảm |
| dev_005 | 25 | units | implemented | - **Đơn vị tính**: đơn vị tính |
| dev_005 | 28 | units | implemented | - **Tên sản phẩm**: tên hàng (file chỉ có mặt hàng có đơn vị lớn) |
| dev_005 | 29 | units | implemented | - **Đơn vị quy đổi**: đơn vị lớn (thùng, hộp, tấn...) |
| dev_005 | 30 | units | implemented | - **Tỉ lệ quy đổi**: hệ số: 1 đơn vị lớn bằng bấy nhiêu đơn vị ngay dưới nó; số kèm tên đơn vị là tính theo đơn vị đó, chỉ có số là tính theo đơn vị cơ bản |
| dev_005 | 31 | units | implemented | - **Đơn vị cơ bản**: đơn vị cơ bản |
| dev_005 | 34 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| dev_005 | 35 | column_mapping | mapped-or-extra | - **Tên sản phẩm**: tên |
| dev_005 | 36 | units | implemented | - **Đơn vị**: đơn vị cơ bản |
| dev_005 | 37 | column_mapping | mapped-or-extra | - **Loại sản phẩm**: nhóm hàng |
| dev_005 | 40 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| dev_005 | 41 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| dev_005 | 42 | column_mapping | mapped-or-extra | - **Mã nhà cung cấp**: mã nhà cung cấp |
| dev_005 | 45 | column_mapping | mapped-or-extra | - **Mã đơn nhập**: mã phiếu nhập |
| dev_005 | 46 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| dev_005 | 47 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| dev_005 | 48 | column_mapping | mapped-or-extra | - **Hạn sử dụng**: hạn sử dụng |
| dev_005 | 49 | units | implemented | - **Số lượng nhập**: số lượng nhập (đơn vị cơ bản) |
| dev_005 | 52 | column_mapping | mapped-or-extra | - **Mã đơn hàng**: mã đơn |
| dev_005 | 53 | column_mapping | mapped-or-extra | - **Mã lô**: số lô |
| dev_005 | 54 | units | implemented | - **Số lượng**: số lượng bán lấy từ lô (đơn vị cơ bản) |
| dev_005 | 55 | row_kinds | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| dev_005 | 55 | units | implemented | - **Số lượng trả**: số lượng khách trả lại (đơn vị cơ bản); lớn hơn 0: đơn đó có trả hàng |
| dev_005 | 58 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| dev_005 | 59 | column_mapping | mapped-or-extra | - **Hoạt chất**: hoạt chất (trống với thực phẩm chức năng, vật tư) |
| dev_005 | 60 | ledger_semantics | partial | - **Thuốc kê đơn**: thuốc kê đơn |
| dev_005 | 63 | dates | implemented | - Dữ liệu có đến hết 10/05/2026. |
| dev_005 | 64 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| dev_005 | 65 | multi_value_columns | implemented | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| dev_005 | 65 | ledger_semantics | partial | - **Thuốc**: **Thuốc kê đơn** đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| dev_005 | 66 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `DanhSachQuyDoi.xlsx`; sản phẩm có nhiều đơn vị lớn thì hệ số ghi theo đơn vị ngay dưới. |
| dev_006 | 3 | column_mapping | mapped-or-extra | File máy POS xuất ra. |
| dev_006 | 6 | column_mapping | mapped-or-extra | - `pos.sqlite` (sqlite) |
| dev_006 | 9 | column_mapping | mapped-or-extra | `chi_nhanh`, `nhan_vien`, `khach_hang`, `nha_cung_cap`, `san_pham`, `don_vi_sp`, `phieu_nhap`, `chi_tiet_nhap`, `don_hang`, `chi_tiet_don`, `thanh_toan`, `tra_hang`, `the_kho`, `lich_su_gia`, `lo_hang`, `chi_tiet_don_lo`, `thong_tin_thuoc` |
| dev_006 | 11 | column_mapping | mapped-or-extra | Mã đơn nối `don_hang` với `chi_tiet_don`. Ngày giờ dạng text. |
| dev_006 | 14 | dates | implemented | - Dữ liệu có đến hết 08/08/2026. |
| dev_006 | 15 | units | implemented | - **Dòng hàng**: `chi_tiet_don.TriGia` là thành tiền của dòng (đã trừ giảm giá dòng); `chi_tiet_don.SLQuyDoi` là số lượng đã đổi ra đơn vị cơ bản. |
| dev_006 | 16 | column_mapping | mapped-or-extra | - **Mã tham chiếu**: `don_hang.MaCaLam` là mã ca bán hàng; `don_hang.MaKhuyenMai` là mã khuyến mãi áp cho đơn (trống: không áp); `the_kho.KieuChungTu`, `the_kho.MaChungTu` là loại và số của chứng từ gốc của dòng thẻ kho (đơn bán, phiếu nhập hoặc phiếu khách trả). |
| dev_006 | 17 | grain | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, `thanh_toan.SoTienThu` là số tiền trả lần đó; `don_hang.TongThanhToan` là số khách phải trả cho cả đơn. |
| dev_006 | 17 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, `thanh_toan.SoTienThu` là số tiền trả lần đó; `don_hang.TongThanhToan` là số khách phải trả cho cả đơn. |
| dev_006 | 18 | units | implemented | - **Giá vốn**: `chi_tiet_don.GiaVonLucBan` là giá vốn một đơn vị bán. |
| dev_006 | 19 | units | implemented | - **Tồn kho**: mỗi dòng `the_kho.TonCuoi` là tồn sau lần nhập/bán/trả đó, theo đơn vị cơ bản; tồn tại một thời điểm là tồn ở dòng cuối của sản phẩm tính đến thời điểm đó. |
| dev_006 | 20 | ledger_semantics | partial | - **Lô, hạn dùng**: mỗi dòng nhập là một lô, số lô không trùng. Một dòng bán có thể lấy từ nhiều lô. Hàng khách trả về lại lô đã bán. |
| dev_006 | 21 | grain | partial | - **Nhập hàng**: `chi_tiet_nhap.DonGiaNhap` là giá nhập một đơn vị, theo đơn vị nhập của dòng; `phieu_nhap.TongGiaTriNhap` là tổng tiền của cả phiếu nhập. |
| dev_006 | 21 | units | implemented | - **Nhập hàng**: `chi_tiet_nhap.DonGiaNhap` là giá nhập một đơn vị, theo đơn vị nhập của dòng; `phieu_nhap.TongGiaTriNhap` là tổng tiền của cả phiếu nhập. |
| dev_006 | 22 | units | implemented | - **Giá bán**: `lich_su_gia.GiaBanLe` (theo đơn vị cơ bản) áp dụng từ `lich_su_gia.NgayApDung` đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu. |
| dev_006 | 22 | ledger_semantics | partial | - **Giá bán**: `lich_su_gia.GiaBanLe` (theo đơn vị cơ bản) áp dụng từ `lich_su_gia.NgayApDung` đến trước lần đổi giá sau của cùng mặt hàng; dòng đầu mỗi mặt hàng là giá lúc bắt đầu dữ liệu. |
| dev_006 | 23 | multi_value_columns | implemented | - **Thuốc**: `thong_tin_thuoc.BanTheoDon` đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| dev_006 | 23 | ledger_semantics | partial | - **Thuốc**: `thong_tin_thuoc.BanTheoDon` đúng (TRUE/1) là thuốc kê đơn. Hoạt chất ghi không kèm hàm lượng (hàm lượng ở tên hàng); nhiều chất nối bằng " + ". |
| dev_006 | 24 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở bảng `don_vi_sp`. |
| dev_007 | 3 | grain | partial | File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng của phiếu). Các file nối với nhau qua mã hàng. |
| dev_007 | 3 | name_joins | implemented | File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng của phiếu). Các file nối với nhau qua mã hàng. |
| dev_007 | 11 | column_mapping | mapped-or-extra | - **Bàn**: bàn |
| dev_007 | 12 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| dev_007 | 13 | column_mapping | mapped-or-extra | - **Nhóm khách hàng**: nhóm khách |
| dev_007 | 14 | column_mapping | mapped-or-extra | - **Mặt hàng**: tên hàng |
| dev_007 | 15 | column_mapping | mapped-or-extra | - **Khu vực**: khu vực của bàn |
| dev_007 | 16 | column_mapping | mapped-or-extra | - **Nguồn**: kênh bán |
| dev_007 | 17 | column_mapping | mapped-or-extra | - **Nội dung**: cột trống, không có dữ liệu |
| dev_007 | 18 | column_mapping | mapped-or-extra | - **Giờ bán**: thời điểm đặt đơn (ngày giờ) |
| dev_007 | 19 | column_mapping | mapped-or-extra | - **Giới tính**: cột trống, không có dữ liệu |
| dev_007 | 20 | column_mapping | mapped-or-extra | - **No.**: số thứ tự dòng trong đơn |
| dev_007 | 21 | column_mapping | mapped-or-extra | - **Ngày giao dịch**: ngày bán |
| dev_007 | 22 | column_mapping | mapped-or-extra | - **Tiến độ**: trạng thái đơn |
| dev_007 | 23 | column_mapping | mapped-or-extra | - **Trạng thái HĐĐT**: cột trống, không có dữ liệu |
| dev_007 | 24 | column_mapping | mapped-or-extra | - **Mã vạch**: mã hàng |
| dev_007 | 25 | grain | implemented | - **Khách trả**: khách đã trả cho cả đơn (lặp lại ở mọi dòng của đơn); tiền của đơn có phí giao gồm cả phí giao (file này không có cột phí giao riêng) |
| dev_007 | 26 | column_mapping | mapped-or-extra | - **Họ tên khách**: tên khách (Khách lẻ nếu không lưu) |
| dev_007 | 27 | column_mapping | mapped-or-extra | - **Mã khách mua**: mã khách (trống nếu khách lẻ) |
| dev_007 | 28 | grain | partial | - **Còn nợ**: khách còn nợ của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_007 | 28 | ledger_semantics | partial | - **Còn nợ**: khách còn nợ của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_007 | 29 | column_mapping | mapped-or-extra | - **Tiền giảm**: tiền giảm của cả dòng |
| dev_007 | 30 | column_mapping | mapped-or-extra | - **Mã bill**: mã đơn |
| dev_007 | 31 | column_mapping | mapped-or-extra | - **Số khách**: số khách của đơn |
| dev_007 | 32 | column_mapping | mapped-or-extra | - **Sluong**: số lượng |
| dev_007 | 33 | column_mapping | mapped-or-extra | - **Nhân viên bán**: mã nhân viên bán |
| dev_007 | 34 | column_mapping | mapped-or-extra | - **Phone**: số điện thoại |
| dev_007 | 35 | grain | implemented | - **Tổng tiền hàng**: tổng tiền hàng của cả đơn, trước giảm giá của đơn (lặp lại ở mọi dòng của đơn) |
| dev_007 | 36 | grain | implemented | - **Giảm giá HĐ**: giảm giá của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_007 | 37 | column_mapping | mapped-or-extra | - **Addr**: địa chỉ |
| dev_007 | 38 | column_mapping | mapped-or-extra | - **Phân loại**: nhóm hàng |
| dev_007 | 39 | units | implemented | - **Số lượng lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| dev_007 | 40 | column_mapping | mapped-or-extra | - **Đơn giá (đ)**: đơn giá |
| dev_007 | 43 | column_mapping | mapped-or-extra | - **Đang kinh doanh**: còn kinh doanh (True/False) |
| dev_007 | 44 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| dev_007 | 45 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| dev_007 | 46 | column_mapping | mapped-or-extra | - **Hàng bán**: tên hàng |
| dev_007 | 47 | column_mapping | mapped-or-extra | - **Nhóm**: nhóm hàng |
| dev_007 | 48 | column_mapping | mapped-or-extra | - **Giá**: giá bán hiện tại |
| dev_007 | 49 | units | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| dev_007 | 49 | dates | implemented | - **Tồn cuối**: tồn kho (đơn vị cơ bản) |
| dev_007 | 50 | column_mapping | mapped-or-extra | - **Mã SKU**: mã hàng |
| dev_007 | 53 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| dev_007 | 54 | column_mapping | mapped-or-extra | - **Tổng tiền phiếu**: tổng tiền phiếu nhập |
| dev_007 | 55 | column_mapping | mapped-or-extra | - **SL nhập**: số lượng nhập |
| dev_007 | 56 | column_mapping | mapped-or-extra | - **Hàng hóa**: tên hàng |
| dev_007 | 57 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| dev_007 | 58 | units | implemented | - **ĐVT nhập**: đơn vị nhập |
| dev_007 | 59 | column_mapping | mapped-or-extra | - **Mã hàng bán**: mã hàng |
| dev_007 | 60 | units | implemented | - **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| dev_007 | 61 | column_mapping | mapped-or-extra | - **Note**: ghi chú |
| dev_007 | 62 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| dev_007 | 63 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| dev_007 | 64 | column_mapping | mapped-or-extra | - **Mã phiếu nhập**: mã phiếu nhập |
| dev_007 | 65 | column_mapping | mapped-or-extra | - **Trạng thái phiếu**: trạng thái phiếu nhập |
| dev_007 | 68 | dates | implemented | - Dữ liệu có đến hết 19/09/2026. |
| dev_007 | 69 | dates | implemented | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| dev_007 | 69 | ledger_semantics | partial | - **Còn nợ**: **Còn nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| dev_007 | 70 | units | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_007 | 70 | dates | implemented | - **Tồn kho**: **Tồn cuối** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_007 | 71 | grain | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| dev_007 | 71 | ledger_semantics | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| dev_007 | 72 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| dev_007 | 73 | grain | partial | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng; **Tổng tiền phiếu** là tổng tiền của cả phiếu nhập. |
| dev_007 | 73 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng; **Tổng tiền phiếu** là tổng tiền của cả phiếu nhập. |
| dev_007 | 74 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| dev_007 | 75 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| dev_007 | 76 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| dev_007 | 77 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| dev_007 | 78 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| dev_007 | 79 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| dev_007 | 80 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| dev_007 | 81 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| dev_007 | 82 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| dev_008 | 3 | grain | partial | File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng của phiếu). Các file nối với nhau qua mã hàng. |
| dev_008 | 3 | name_joins | implemented | File xuất từ phần mềm bán hàng, 3 danh sách: chi tiết hoá đơn (mỗi dòng một mặt hàng trong đơn; thông tin đơn, khách lặp lại ở mọi dòng của đơn), danh mục hàng kèm tồn kho, chi tiết nhập hàng (thông tin phiếu nhập lặp lại ở mọi dòng của phiếu). Các file nối với nhau qua mã hàng. |
| dev_008 | 12 | column_mapping | mapped-or-extra | - **Bill**: mã đơn |
| dev_008 | 13 | column_mapping | mapped-or-extra | - **Trạng thái HĐĐT**: cột trống, không có dữ liệu |
| dev_008 | 14 | column_mapping | mapped-or-extra | - **Mã người mua**: mã khách (trống nếu khách lẻ) |
| dev_008 | 15 | column_mapping | mapped-or-extra | - **Bàn**: bàn |
| dev_008 | 16 | units | implemented | - **Đơn vị (tính)**: đơn vị tính |
| dev_008 | 17 | grain | partial | - **Phi ship**: phí giao hàng của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 18 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| dev_008 | 19 | column_mapping | mapped-or-extra | - **Giảm (đ)**: tiền giảm của cả dòng |
| dev_008 | 20 | column_mapping | mapped-or-extra | - **Giờ bán**: thời điểm đặt đơn (ngày giờ) |
| dev_008 | 21 | grain | partial | - **Tổng tiền hàng**: tổng tiền hàng của cả đơn, trước giảm giá của đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 22 | column_mapping | mapped-or-extra | - **Addr**: địa chỉ |
| dev_008 | 23 | column_mapping | mapped-or-extra | - **Giới tính**: cột trống, không có dữ liệu |
| dev_008 | 24 | grain | partial | - **Giảm giá HĐ**: giảm giá của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 25 | column_mapping | mapped-or-extra | - **Nhóm hàng**: nhóm hàng |
| dev_008 | 26 | column_mapping | mapped-or-extra | - **Khách**: tên khách (Khách lẻ nếu không lưu) |
| dev_008 | 27 | column_mapping | mapped-or-extra | - **Số dòng**: số thứ tự dòng trong đơn |
| dev_008 | 28 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| dev_008 | 29 | column_mapping | mapped-or-extra | - **Nhóm khách hàng**: nhóm khách |
| dev_008 | 30 | column_mapping | mapped-or-extra | - **Số ĐT**: số điện thoại |
| dev_008 | 31 | units | implemented | - **SL lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| dev_008 | 32 | column_mapping | mapped-or-extra | - **TT đơn**: trạng thái đơn |
| dev_008 | 33 | column_mapping | mapped-or-extra | - **SLg**: số lượng |
| dev_008 | 34 | grain | partial | - **Note**: ghi chú của đơn (lặp lại ở mọi dòng của đơn): đơn ghi nợ thì ghi khách đã đưa / còn thiếu bao nhiêu |
| dev_008 | 35 | column_mapping | mapped-or-extra | - **Ngày xuất**: ngày bán |
| dev_008 | 36 | column_mapping | mapped-or-extra | - **Nhân viên bán**: mã nhân viên bán |
| dev_008 | 37 | grain | partial | - **Tong tien**: khách cần trả cho cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 38 | column_mapping | mapped-or-extra | - **Kênh bán**: kênh bán |
| dev_008 | 39 | column_mapping | mapped-or-extra | - **Đơn giá (đ)**: đơn giá |
| dev_008 | 40 | column_mapping | mapped-or-extra | - **Ma hang**: mã hàng |
| dev_008 | 41 | column_mapping | mapped-or-extra | - **Thanh toán bằng**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| dev_008 | 42 | column_mapping | mapped-or-extra | - **Số khách**: số khách của đơn |
| dev_008 | 43 | column_mapping | mapped-or-extra | - **Khu vực**: khu vực của bàn |
| dev_008 | 46 | column_mapping | mapped-or-extra | - **Bill**: mã đơn |
| dev_008 | 47 | column_mapping | mapped-or-extra | - **Trạng thái HĐĐT**: cột trống, không có dữ liệu |
| dev_008 | 48 | column_mapping | mapped-or-extra | - **Mã người mua**: mã khách (trống nếu khách lẻ) |
| dev_008 | 49 | column_mapping | mapped-or-extra | - **Bàn**: bàn |
| dev_008 | 50 | units | implemented | - **Đơn vị (tính)**: đơn vị tính |
| dev_008 | 51 | grain | partial | - **Phi ship**: phí giao hàng của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 52 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền sau giảm |
| dev_008 | 53 | column_mapping | mapped-or-extra | - **Giảm (đ)**: tiền giảm của cả dòng |
| dev_008 | 54 | column_mapping | mapped-or-extra | - **Giờ bán**: thời điểm đặt đơn (ngày giờ) |
| dev_008 | 55 | grain | partial | - **Tổng tiền hàng**: tổng tiền hàng của cả đơn, trước giảm giá của đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 56 | column_mapping | mapped-or-extra | - **Addr**: địa chỉ |
| dev_008 | 57 | column_mapping | mapped-or-extra | - **Giới tính**: cột trống, không có dữ liệu |
| dev_008 | 58 | grain | partial | - **Giảm giá HĐ**: giảm giá của cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 59 | column_mapping | mapped-or-extra | - **Nhóm hàng**: nhóm hàng |
| dev_008 | 60 | column_mapping | mapped-or-extra | - **Khách**: tên khách (Khách lẻ nếu không lưu) |
| dev_008 | 61 | column_mapping | mapped-or-extra | - **Số dòng**: số thứ tự dòng trong đơn |
| dev_008 | 62 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| dev_008 | 63 | column_mapping | mapped-or-extra | - **Nhóm khách hàng**: nhóm khách |
| dev_008 | 64 | column_mapping | mapped-or-extra | - **Số ĐT**: số điện thoại |
| dev_008 | 65 | units | implemented | - **SL lẻ**: số lượng đã đổi ra đơn vị cơ bản |
| dev_008 | 66 | column_mapping | mapped-or-extra | - **TT đơn**: trạng thái đơn |
| dev_008 | 67 | column_mapping | mapped-or-extra | - **SLg**: số lượng |
| dev_008 | 68 | grain | partial | - **Note**: ghi chú của đơn (lặp lại ở mọi dòng của đơn): đơn ghi nợ thì ghi khách đã đưa / còn thiếu bao nhiêu |
| dev_008 | 69 | column_mapping | mapped-or-extra | - **Ngày xuất**: ngày bán |
| dev_008 | 70 | column_mapping | mapped-or-extra | - **Nhân viên bán**: mã nhân viên bán |
| dev_008 | 71 | grain | partial | - **Tong tien**: khách cần trả cho cả đơn (lặp lại ở mọi dòng của đơn) |
| dev_008 | 72 | column_mapping | mapped-or-extra | - **Kênh bán**: kênh bán |
| dev_008 | 73 | column_mapping | mapped-or-extra | - **Đơn giá (đ)**: đơn giá |
| dev_008 | 74 | column_mapping | mapped-or-extra | - **Ma hang**: mã hàng |
| dev_008 | 75 | column_mapping | mapped-or-extra | - **Thanh toán bằng**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| dev_008 | 76 | column_mapping | mapped-or-extra | - **Số khách**: số khách của đơn |
| dev_008 | 77 | column_mapping | mapped-or-extra | - **Khu vực**: khu vực của bàn |
| dev_008 | 80 | column_mapping | mapped-or-extra | - **Hàng**: tên hàng |
| dev_008 | 81 | column_mapping | mapped-or-extra | - **Đang kinh doanh**: còn kinh doanh (True/False) |
| dev_008 | 82 | column_mapping | mapped-or-extra | - **Mã sản phẩm bán**: mã hàng |
| dev_008 | 83 | units | implemented | - **DVT**: đơn vị cơ bản |
| dev_008 | 84 | units | implemented | - **Tồn thực**: tồn kho (đơn vị cơ bản) |
| dev_008 | 85 | column_mapping | mapped-or-extra | - **Loại hàng**: nhóm hàng |
| dev_008 | 86 | column_mapping | mapped-or-extra | - **Giá vốn**: giá vốn |
| dev_008 | 87 | column_mapping | mapped-or-extra | - **Giá hiện tại**: giá bán hiện tại |
| dev_008 | 90 | units | implemented | - **Giá nhập**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| dev_008 | 91 | column_mapping | mapped-or-extra | - **Mã NCC**: mã nhà cung cấp |
| dev_008 | 92 | column_mapping | mapped-or-extra | - **Trạng thái phiếu**: trạng thái phiếu nhập |
| dev_008 | 93 | column_mapping | mapped-or-extra | - **Ngày nhập**: ngày nhập |
| dev_008 | 94 | column_mapping | mapped-or-extra | - **STT**: số thứ tự dòng trong phiếu nhập |
| dev_008 | 95 | column_mapping | mapped-or-extra | - **Mã phiếu nhập**: mã phiếu nhập |
| dev_008 | 96 | column_mapping | mapped-or-extra | - **Tổng tiền phiếu**: tổng tiền phiếu nhập |
| dev_008 | 97 | column_mapping | mapped-or-extra | - **Lưu ý**: ghi chú |
| dev_008 | 98 | column_mapping | mapped-or-extra | - **Tên mặt hàng**: tên hàng |
| dev_008 | 99 | column_mapping | mapped-or-extra | - **Mã vạch**: mã hàng |
| dev_008 | 100 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| dev_008 | 101 | column_mapping | mapped-or-extra | - **SL nhập**: số lượng nhập |
| dev_008 | 102 | units | implemented | - **ĐVT nhập**: đơn vị nhập |
| dev_008 | 105 | dates | implemented | - Dữ liệu có đến hết 22/07/2026. |
| dev_008 | 106 | dates | implemented | - **Còn nợ**: ghi chú nợ ở **Note** là tình trạng của đơn tính đến hết ngày cuối dữ liệu. |
| dev_008 | 106 | ledger_semantics | partial | - **Còn nợ**: ghi chú nợ ở **Note** là tình trạng của đơn tính đến hết ngày cuối dữ liệu. |
| dev_008 | 107 | units | implemented | - **Tồn kho**: **Tồn thực** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_008 | 107 | dates | implemented | - **Tồn kho**: **Tồn thực** là tồn cuối ngày cuối có dữ liệu, theo đơn vị cơ bản. |
| dev_008 | 108 | grain | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| dev_008 | 108 | ledger_semantics | partial | - **Bàn**: đơn ăn tại quán có đúng một bàn (**Bàn**), kể cả đơn huỷ; đơn giao đi không có bàn. **Số khách** là số khách của đơn; một bàn có nhiều đơn trong ngày. |
| dev_008 | 109 | row_kinds | partial | - **Phí phục vụ**: đơn ngồi phòng lạnh (không huỷ, không ghi nợ) có thêm dòng hàng "Phí phục vụ": phí phục vụ phòng lạnh của đơn, tính theo tiền món, đã ghi sẵn thành tiền. |
| dev_008 | 110 | grain | partial | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng; **Tổng tiền phiếu** là tổng tiền của cả phiếu nhập. |
| dev_008 | 110 | units | implemented | - **Nhập hàng**: **Giá nhập** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng; **Tổng tiền phiếu** là tổng tiền của cả phiếu nhập. |
| dev_008 | 111 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| dev_008 | 112 | units | implemented | - Bia Tiger lon: 1 thùng = 24 lon |
| dev_008 | 113 | units | implemented | - Bia Sài Gòn Special lon: 1 thùng = 24 lon |
| dev_008 | 114 | units | implemented | - Coca-Cola lon: 1 thùng = 24 lon |
| dev_008 | 115 | units | implemented | - Bia Tiger Bạc lon: 1 thùng = 24 lon |
| dev_008 | 116 | units | implemented | - Nước suối: 1 thùng = 24 chai |
| dev_008 | 117 | units | implemented | - Bia Heineken lon: 1 thùng = 24 lon |
| dev_008 | 118 | units | implemented | - Bia Sài Gòn Lager chai: 1 két = 20 chai |
| dev_008 | 119 | units | implemented | - 7Up lon: 1 thùng = 24 lon |
| dev_009 | 3 | grain | partial | Danh sách hoá đơn, một file CSV: mỗi dòng một đơn hàng (hoá đơn), không có chi tiết mặt hàng trong đơn. |
| dev_009 | 9 | column_mapping | mapped-or-extra | - **Ngày tháng**: ngày bán |
| dev_009 | 10 | column_mapping | mapped-or-extra | - **Trạng thái đơn**: trạng thái đơn |
| dev_009 | 11 | grain | implemented | - **TongTien**: số khách phải trả cho cả đơn (đã tính giảm giá của đơn và phí giao) |
| dev_009 | 12 | column_mapping | mapped-or-extra | - **Mã hóa đơn**: mã đơn |
| dev_009 | 13 | ledger_semantics | partial | - **Nợ**: số khách còn nợ của đơn (đơn huỷ: 0) |
| dev_009 | 14 | column_mapping | mapped-or-extra | - **Đã thu**: đã thanh toán |
| dev_009 | 15 | column_mapping | mapped-or-extra | - **Đối tác**: tên khách (Khách lẻ nếu không lưu) |
| dev_009 | 16 | column_mapping | mapped-or-extra | - **Giá trị hàng**: tiền hàng của đơn: cộng thành tiền các mặt hàng, trước giảm giá của đơn, chưa gồm phí giao |
| dev_009 | 19 | dates | implemented | - Dữ liệu có đến hết 24/06/2026. |
| dev_009 | 20 | dates | implemented | - **Còn nợ**: **Nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| dev_009 | 20 | ledger_semantics | partial | - **Còn nợ**: **Nợ** là số khách còn nợ của đơn, tính đến hết ngày cuối dữ liệu. |
| dev_010 | 3 | name_joins | implemented | Dữ liệu bán hàng của tiệm, gồm vài file nối với nhau qua mã. |
| dev_010 | 13 | column_mapping | mapped-or-extra | - **Kênh đặt**: kênh bán |
| dev_010 | 14 | grain | implemented | - **Thành tiền**: tổng tiền đơn |
| dev_010 | 15 | column_mapping | mapped-or-extra | - **Số CT**: mã đơn |
| dev_010 | 16 | ledger_semantics | partial | - **Con no**: còn nợ |
| dev_010 | 17 | column_mapping | mapped-or-extra | - **Date**: ngày bán |
| dev_010 | 18 | column_mapping | mapped-or-extra | - **Phương thức TT**: hình thức thanh toán của đơn: cash tiền mặt, transfer chuyển khoản, ewallet ví điện tử, cod giao hàng thu tiền, debt ghi nợ |
| dev_010 | 19 | column_mapping | mapped-or-extra | - **Tiền giảm**: giảm giá |
| dev_010 | 20 | column_mapping | mapped-or-extra | - **Phí vận chuyển**: phí giao hàng |
| dev_010 | 21 | column_mapping | mapped-or-extra | - **Khách trả**: đã thanh toán |
| dev_010 | 22 | column_mapping | mapped-or-extra | - **Mã thẻ**: mã khách (trống nếu khách lẻ) |
| dev_010 | 23 | column_mapping | mapped-or-extra | - **Xử lý**: trạng thái đơn |
| dev_010 | 26 | column_mapping | mapped-or-extra | - **Mã bill**: mã đơn |
| dev_010 | 27 | column_mapping | mapped-or-extra | - **Cộng**: thành tiền sau giảm |
| dev_010 | 28 | column_mapping | mapped-or-extra | - **CK**: giảm giá |
| dev_010 | 29 | column_mapping | mapped-or-extra | - **SoLuong**: số lượng |
| dev_010 | 30 | column_mapping | mapped-or-extra | - **Mã H.hóa**: mã hàng |
| dev_010 | 31 | units | implemented | - **SL quy đổi**: số lượng đã đổi ra đơn vị cơ bản |
| dev_010 | 32 | column_mapping | mapped-or-extra | - **No.**: số thứ tự dòng trong đơn |
| dev_010 | 33 | column_mapping | mapped-or-extra | - **Đơn giá (đ)**: đơn giá |
| dev_010 | 34 | units | implemented | - **dvt**: đơn vị tính |
| dev_010 | 37 | units | implemented | - **Đơn vị tính**: đơn vị cơ bản |
| dev_010 | 38 | column_mapping | mapped-or-extra | - **Nhóm hàng**: nhóm hàng |
| dev_010 | 39 | column_mapping | mapped-or-extra | - **ten_hang**: tên |
| dev_010 | 40 | column_mapping | mapped-or-extra | - **Giá bán**: giá bán hiện tại |
| dev_010 | 41 | column_mapping | mapped-or-extra | - **Mã vạch**: mã hàng |
| dev_010 | 44 | column_mapping | mapped-or-extra | - **Khách lẻ/sỉ**: tên |
| dev_010 | 45 | column_mapping | mapped-or-extra | - **Loại khách**: nhóm khách |
| dev_010 | 46 | column_mapping | mapped-or-extra | - **Mã khách**: mã khách |
| dev_010 | 47 | column_mapping | mapped-or-extra | - **Phone**: số điện thoại |
| dev_010 | 50 | column_mapping | mapped-or-extra | - **Loại TT**: hình thức thanh toán |
| dev_010 | 51 | column_mapping | mapped-or-extra | - **Ngay thu**: thời điểm thu |
| dev_010 | 52 | column_mapping | mapped-or-extra | - **So tien**: số tiền |
| dev_010 | 53 | column_mapping | mapped-or-extra | - **Mã đơn**: mã đơn |
| dev_010 | 54 | column_mapping | mapped-or-extra | - **Mã TT**: mã phiếu thu |
| dev_010 | 57 | dates | implemented | - Dữ liệu có đến hết 06/09/2026. |
| dev_010 | 58 | grain | implemented | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **So tien** là số tiền trả lần đó; **Thành tiền** là số khách phải trả cho cả đơn. |
| dev_010 | 58 | ledger_semantics | partial | - **Công nợ**: mỗi lần khách trả tiền cho một đơn là một dòng, **So tien** là số tiền trả lần đó; **Thành tiền** là số khách phải trả cho cả đơn. |
| dev_010 | 59 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng: |
| dev_010 | 60 | units | implemented | - Tã dán Bobby size M 76 miếng: 1 thùng = 4 gói |
| dev_010 | 61 | units | implemented | - Tã quần Huggies Dry size L 68 miếng: 1 thùng = 4 gói |
| dev_010 | 62 | units | implemented | - Tã dán Merries size M 64 miếng: 1 thùng = 4 gói |
| dev_010 | 63 | units | implemented | - Miếng lót sơ sinh Bobby Newborn 1 108 miếng: 1 thùng = 6 gói |
| dev_010 | 64 | units | implemented | - Bột ăn dặm Ridielac Gold gạo sữa 200g: 1 thùng = 12 hộp |
| dev_010 | 65 | units | implemented | - Khăn ướt Bobby không mùi 100 tờ: 1 lốc = 4 gói |
| dev_010 | 66 | units | implemented | - Khăn ướt Bobby không mùi 100 tờ: 1 thùng = 24 gói |
| dev_010 | 67 | units | implemented | - Sữa tắm gội Johnson's Baby 500ml: 1 thùng = 12 chai |
| dev_010 | 68 | units | implemented | - Sữa tắm Lactacyd BB 250ml: 1 thùng = 12 chai |
| dev_010 | 69 | units | implemented | - Nước giặt xả D-nee 3000ml: 1 thùng = 4 can |
| dev_010 | 70 | units | implemented | - Váng sữa Monte vani vỉ 4 hộp 55g: 1 thùng = 6 vỉ |
| dev_010 | 71 | units | implemented | - Phấn rôm Johnson's Baby 200g: 1 thùng = 24 chai |
| dev_010 | 72 | units | implemented | - Tắm gội toàn thân D-nee Pure 380ml: 1 thùng = 12 chai |
| dev_010 | 73 | units | implemented | - Nước rửa bình sữa D-nee 620ml: 1 thùng = 12 chai |
| dev_010 | 74 | units | implemented | - Tã quần Moony size L 44 miếng: 1 thùng = 4 gói |
| dev_010 | 75 | units | implemented | - Tã dán Huggies Dry Newborn 60 miếng: 1 thùng = 6 gói |
| dev_010 | 76 | units | implemented | - Tã quần Bobby size XL 62 miếng: 1 thùng = 4 gói |
| dev_010 | 77 | units | implemented | - Cháo tươi SG Food Baby gà cà rốt 240g: 1 thùng = 30 gói |
| dev_010 | 78 | units | implemented | - Tăm bông trẻ em Sakura hộp 180 que: 1 lốc = 12 hộp |
| dev_010 | 79 | units | implemented | - Phô mai Con Bò Cười hộp 8 miếng: 1 thùng = 24 hộp |
| dev_010 | 80 | units | implemented | - Sữa pha sẵn GrowPLUS+ đỏ 110ml lốc 4: 1 thùng = 12 lốc |
| dev_011 | 3 | alias_tables | ignored | Sổ bán hàng của cửa hàng điện thoại, chủ tiệm tự ghi trên Excel: sheet `Ghi tắt` (cách ghi tắt tên hàng và loại hàng) và sheet `Sổ bán hàng` cả kỳ, mỗi dòng một mặt hàng của một đơn. |
| dev_011 | 9 | column_mapping | mapped-or-extra | - **Ngày**: ngày bán |
| dev_011 | 10 | column_mapping | mapped-or-extra | - **STT**: số thứ tự đơn (hoá đơn) trong sổ |
| dev_011 | 11 | column_mapping | mapped-or-extra | - **Khách**: tên khách (khách không lưu: khách lẻ) |
| dev_011 | 12 | alias_tables | ignored | - **Hàng**: hàng bán, có thể ghi tắt (tra ở sheet Ghi tắt) |
| dev_011 | 13 | multi_value_columns | partial | - **IMEI**: IMEI của máy bán (máy mới, máy cũ), dòng 2 máy ghi 2 số cách nhau " / "; phụ kiện để trống |
| dev_011 | 14 | column_mapping | mapped-or-extra | - **SL**: số lượng |
| dev_011 | 15 | column_mapping | mapped-or-extra | - **Giá**: đơn giá một máy / một cái |
| dev_011 | 16 | column_mapping | mapped-or-extra | - **Thành tiền**: thành tiền của dòng |
| dev_011 | 17 | grain | partial | - **Bớt**: tiền bớt cho cả đơn (trống: không bớt) |
| dev_011 | 18 | adjustment_links | ignored | - **Thu máy cũ**: tiền thu máy cũ của khách, trừ vào tiền đơn (trống: không thu máy) |
| dev_011 | 19 | grain | partial | - **Khách trả**: số tiền khách trả cho cả đơn, đã trừ bớt và thu máy cũ |
| dev_011 | 19 | adjustment_links | ignored | - **Khách trả**: số tiền khách trả cho cả đơn, đã trừ bớt và thu máy cũ |
| dev_011 | 20 | row_kinds | partial | - **Ghi chú**: ghi chú của đơn; đơn khách trả lại hàng ghi ở đây |
| dev_011 | 23 | dates | implemented | - Dữ liệu có đến hết 31/07/2026. |
| dev_011 | 24 | row_kinds | partial | - **Đơn khách trả lại**: **Ghi chú** của đơn ghi khách trả lại. |
| dev_011 | 25 | grain | partial | - **Tiền khách trả**: **Khách trả** là số tiền khách trả cho cả đơn (không phải của dòng), đã bớt và đã trừ tiền thu máy cũ; ô bớt, thu máy cũ để trống là không có khoản đó. |
| dev_011 | 25 | adjustment_links | ignored | - **Tiền khách trả**: **Khách trả** là số tiền khách trả cho cả đơn (không phải của dòng), đã bớt và đã trừ tiền thu máy cũ; ô bớt, thu máy cũ để trống là không có khoản đó. |
| dev_011 | 26 | alias_tables | ignored | - **Ghi tắt, loại hàng**: sheet `Ghi tắt` cho tên đầy đủ và loại hàng (máy mới, máy cũ, phụ kiện) của từng cách ghi tắt. Máy có IMEI (**IMEI**), phụ kiện không. |
| dev_012 | 3 | grain | partial | Sổ sửa xe chủ tiệm tự ghi trên Excel, mỗi tháng một sheet: mỗi dòng một lượt xe vào sửa (một phiếu), không ghi mã phiếu, không ghi tên khách. Ô Làm gì ghi mọi việc của phiếu. Tiền là tổng cả phiếu, không ghi tiền từng việc. File DanhSachTho.xlsx ghi họ tên, phần trăm hoa hồng các thợ; sổ ghi thợ theo tên gọi. Phiếu ghi chú bảo hành, Tiền 0: xe quay lại bảo hành việc của một phiếu trước, tiệm không thu tiền. |
| dev_012 | 3 | alias_tables | ignored | Sổ sửa xe chủ tiệm tự ghi trên Excel, mỗi tháng một sheet: mỗi dòng một lượt xe vào sửa (một phiếu), không ghi mã phiếu, không ghi tên khách. Ô Làm gì ghi mọi việc của phiếu. Tiền là tổng cả phiếu, không ghi tiền từng việc. File DanhSachTho.xlsx ghi họ tên, phần trăm hoa hồng các thợ; sổ ghi thợ theo tên gọi. Phiếu ghi chú bảo hành, Tiền 0: xe quay lại bảo hành việc của một phiếu trước, tiệm không thu tiền. |
| dev_012 | 3 | multi_value_columns | partial | Sổ sửa xe chủ tiệm tự ghi trên Excel, mỗi tháng một sheet: mỗi dòng một lượt xe vào sửa (một phiếu), không ghi mã phiếu, không ghi tên khách. Ô Làm gì ghi mọi việc của phiếu. Tiền là tổng cả phiếu, không ghi tiền từng việc. File DanhSachTho.xlsx ghi họ tên, phần trăm hoa hồng các thợ; sổ ghi thợ theo tên gọi. Phiếu ghi chú bảo hành, Tiền 0: xe quay lại bảo hành việc của một phiếu trước, tiệm không thu tiền. |
| dev_012 | 3 | ledger_semantics | partial | Sổ sửa xe chủ tiệm tự ghi trên Excel, mỗi tháng một sheet: mỗi dòng một lượt xe vào sửa (một phiếu), không ghi mã phiếu, không ghi tên khách. Ô Làm gì ghi mọi việc của phiếu. Tiền là tổng cả phiếu, không ghi tiền từng việc. File DanhSachTho.xlsx ghi họ tên, phần trăm hoa hồng các thợ; sổ ghi thợ theo tên gọi. Phiếu ghi chú bảo hành, Tiền 0: xe quay lại bảo hành việc của một phiếu trước, tiệm không thu tiền. |
| dev_012 | 10 | column_mapping | mapped-or-extra | - **Ngày**: ngày sửa |
| dev_012 | 11 | composite_columns | ignored | - **Xe**: dòng xe và biển số ghi chung một ô |
| dev_012 | 12 | multi_value_columns | partial | - **Làm gì**: các việc đã làm cho xe, nhiều việc ghi chung một ô |
| dev_012 | 12 | composite_columns | ignored | - **Làm gì**: các việc đã làm cho xe, nhiều việc ghi chung một ô |
| dev_012 | 13 | alias_tables | ignored | - **Thợ**: thợ làm phiếu, ghi tên gọi |
| dev_012 | 14 | grain | implemented | - **Tiền**: tổng tiền cả phiếu |
| dev_012 | 15 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| dev_012 | 18 | alias_tables | ignored | - **Họ tên**: họ tên thợ |
| dev_012 | 19 | column_mapping | mapped-or-extra | - **Ngày vào làm**: ngày vào làm |
| dev_012 | 20 | ledger_semantics | partial | - **Hoa hồng (%)**: phần trăm hoa hồng của thợ, tính trên tổng Tiền các phiếu thợ làm trong tháng |
| dev_012 | 23 | dates | implemented | - Dữ liệu có đến hết 31/08/2026. |
| dev_013 | 3 | row_kinds | partial | Sổ sách Excel của tiệm mẹ và bé. `BanHang_<năm>.xlsx`: sổ bán hàng, mỗi tháng một sheet, header gộp 2 dòng (nhóm Hàng hoá, Tiền ở dòng trên). Mỗi dòng một mặt hàng khách mua; một hoá đơn nhiều dòng cùng số HĐ. Ngay sau các dòng hàng của một hoá đơn có thể có dòng không phải hàng, chỉ ghi HĐ, tên và TT: "Voucher" (tiền giảm của hoá đơn từ các chương trình ở sheet KhuyenMai, TT ghi số âm), "Dùng <n> điểm" (khách dùng n điểm thành viên, mỗi điểm trừ 100đ, TT ghi số âm), "Phí ship" (phí giao hàng khách trả thêm). `QuanLy.xlsx`: danh mục hàng (DanhMuc), khách thành viên (KhachHang), sổ nhập hàng (NhapHang), chương trình khuyến mãi (KhuyenMai), mỗi danh sách một sheet. Sổ không có mã hàng, mã khách: nối qua tên hàng, tên khách. |
| dev_013 | 3 | name_joins | implemented | Sổ sách Excel của tiệm mẹ và bé. `BanHang_<năm>.xlsx`: sổ bán hàng, mỗi tháng một sheet, header gộp 2 dòng (nhóm Hàng hoá, Tiền ở dòng trên). Mỗi dòng một mặt hàng khách mua; một hoá đơn nhiều dòng cùng số HĐ. Ngay sau các dòng hàng của một hoá đơn có thể có dòng không phải hàng, chỉ ghi HĐ, tên và TT: "Voucher" (tiền giảm của hoá đơn từ các chương trình ở sheet KhuyenMai, TT ghi số âm), "Dùng <n> điểm" (khách dùng n điểm thành viên, mỗi điểm trừ 100đ, TT ghi số âm), "Phí ship" (phí giao hàng khách trả thêm). `QuanLy.xlsx`: danh mục hàng (DanhMuc), khách thành viên (KhachHang), sổ nhập hàng (NhapHang), chương trình khuyến mãi (KhuyenMai), mỗi danh sách một sheet. Sổ không có mã hàng, mã khách: nối qua tên hàng, tên khách. |
| dev_013 | 11 | column_mapping | mapped-or-extra | - **ĐG**: đơn giá |
| dev_013 | 12 | row_kinds | partial | - **TT**: thành tiền của dòng; Voucher, Dùng điểm ghi số âm (trừ vào hoá đơn), Phí ship ghi phí giao |
| dev_013 | 13 | row_kinds | partial | - **SL**: số lượng (trống ở dòng không phải hàng) |
| dev_013 | 14 | units | implemented | - **ĐVT**: đơn vị tính |
| dev_013 | 15 | row_kinds | partial | - **Tên hàng**: tên hàng; dòng không phải hàng ghi Voucher, Dùng <n> điểm hoặc Phí ship |
| dev_013 | 16 | row_kinds | partial | - **HĐ**: số hoá đơn, ghi ở mọi dòng của hoá đơn kể cả dòng Voucher / Dùng điểm / Phí ship |
| dev_013 | 17 | row_kinds | partial | - **Ngày**: ngày bán (dòng Voucher / Dùng điểm / Phí ship để trống) |
| dev_013 | 18 | row_kinds | partial | - **Khách**: tên khách thành viên (Khách lẻ nếu không lưu); dòng không phải hàng để trống |
| dev_013 | 19 | row_kinds | partial | - **Kênh**: kênh bán: Tại tiệm, Zalo (khách nhắn đặt, tiệm giao), Sàn TMĐT (bán trên sàn thương mại điện tử); dòng không phải hàng để trống |
| dev_013 | 20 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú của đơn; đơn huỷ hoặc đang giao được ghi ở đây, không có cột trạng thái riêng |
| dev_013 | 23 | column_mapping | mapped-or-extra | - **ĐG**: đơn giá |
| dev_013 | 24 | row_kinds | partial | - **TT**: thành tiền của dòng; Voucher, Dùng điểm ghi số âm (trừ vào hoá đơn), Phí ship ghi phí giao |
| dev_013 | 25 | row_kinds | partial | - **SL**: số lượng (trống ở dòng không phải hàng) |
| dev_013 | 26 | units | implemented | - **ĐVT**: đơn vị tính |
| dev_013 | 27 | row_kinds | partial | - **Tên hàng**: tên hàng; dòng không phải hàng ghi Voucher, Dùng <n> điểm hoặc Phí ship |
| dev_013 | 28 | row_kinds | partial | - **HĐ**: số hoá đơn, ghi ở mọi dòng của hoá đơn kể cả dòng Voucher / Dùng điểm / Phí ship |
| dev_013 | 29 | row_kinds | partial | - **Ngày**: ngày bán (dòng Voucher / Dùng điểm / Phí ship để trống) |
| dev_013 | 30 | row_kinds | partial | - **Khách**: tên khách thành viên (Khách lẻ nếu không lưu); dòng không phải hàng để trống |
| dev_013 | 31 | row_kinds | partial | - **Kênh**: kênh bán: Tại tiệm, Zalo (khách nhắn đặt, tiệm giao), Sàn TMĐT (bán trên sàn thương mại điện tử); dòng không phải hàng để trống |
| dev_013 | 32 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú của đơn; đơn huỷ hoặc đang giao được ghi ở đây, không có cột trạng thái riêng |
| dev_013 | 35 | column_mapping | mapped-or-extra | - **Tên hàng**: tên hàng |
| dev_013 | 36 | alias_tables | ignored | - **Tên gọi khác**: tên gọi khác hay dùng (sữa, bỉm), nhiều cách cách nhau dấu phẩy |
| dev_013 | 36 | multi_value_columns | partial | - **Tên gọi khác**: tên gọi khác hay dùng (sữa, bỉm), nhiều cách cách nhau dấu phẩy |
| dev_013 | 37 | column_mapping | mapped-or-extra | - **Nhóm**: nhóm hàng |
| dev_013 | 38 | column_mapping | mapped-or-extra | - **Hãng**: hãng |
| dev_013 | 39 | column_mapping | mapped-or-extra | - **Số / Size**: số của sữa (theo tuổi) hoặc size (bỉm, núm ti); trống nếu không có |
| dev_013 | 40 | units | implemented | - **ĐVT**: đơn vị cơ bản |
| dev_013 | 41 | units | implemented | - **Quy đổi**: quy đổi đơn vị lớn ra ĐVT, vd "1 thùng = 4 bịch"; trống nếu chỉ bán theo ĐVT |
| dev_013 | 44 | column_mapping | mapped-or-extra | - **Tên KH**: tên khách |
| dev_013 | 45 | column_mapping | mapped-or-extra | - **SĐT**: số điện thoại |
| dev_013 | 46 | column_mapping | mapped-or-extra | - **Tên bé**: tên ở nhà của bé |
| dev_013 | 47 | column_mapping | mapped-or-extra | - **Ngày đăng ký**: ngày đăng ký thành viên; chỉ hoá đơn từ ngày này mới tích, dùng điểm |
| dev_013 | 48 | dates | implemented | - **Điểm hiện có**: điểm còn đến hết ngày cuối dữ liệu |
| dev_013 | 51 | column_mapping | mapped-or-extra | - **Ngày**: ngày nhập |
| dev_013 | 52 | column_mapping | mapped-or-extra | - **Số phiếu**: mã phiếu nhập |
| dev_013 | 53 | column_mapping | mapped-or-extra | - **Nhà cung cấp**: nhà cung cấp |
| dev_013 | 54 | column_mapping | mapped-or-extra | - **Hàng**: tên hàng |
| dev_013 | 55 | column_mapping | mapped-or-extra | - **SL**: số lượng nhập |
| dev_013 | 56 | units | implemented | - **ĐVT**: đơn vị nhập |
| dev_013 | 57 | units | implemented | - **Đơn giá**: giá nhập một đơn vị (theo đơn vị nhập của dòng) |
| dev_013 | 58 | column_mapping | mapped-or-extra | - **Thành tiền**: tiền nhập của cả dòng |
| dev_013 | 59 | column_mapping | mapped-or-extra | - **Ghi chú**: ghi chú |
| dev_013 | 62 | column_mapping | mapped-or-extra | - **Chương trình**: tên chương trình |
| dev_013 | 63 | column_mapping | mapped-or-extra | - **Hàng áp dụng**: hàng áp dụng (Tất cả: mọi hoá đơn đủ điều kiện ghi ở tên) |
| dev_013 | 64 | column_mapping | mapped-or-extra | - **Từ ngày**: từ ngày |
| dev_013 | 65 | column_mapping | mapped-or-extra | - **Đến ngày**: đến ngày (tính cả ngày này) |
| dev_013 | 68 | dates | implemented | - Dữ liệu có đến hết 30/06/2026. |
| dev_013 | 69 | units | implemented | - **Nhập hàng**: **Đơn giá** là giá nhập một đơn vị, theo đơn vị nhập của dòng; **Thành tiền** là tiền nhập của cả dòng. |
| dev_013 | 70 | units | implemented | - **Quy đổi đơn vị**: số lượng ghi theo đơn vị của dòng, hệ số quy đổi ở `QuanLy.xlsx`. |
| dev_014 | 3 | alias_tables | ignored | Cửa hàng điện thoại gửi các sổ tự ghi trên Excel (mục File): sổ bán hàng (sheet `Ghi tắt` và mỗi tháng một sheet) và các sổ phụ: sổ thu máy cũ một file; sổ nợ, sổ góp, sổ bảo hành chung một file, mỗi sổ một sheet. Các sổ nối với nhau qua số thứ tự đơn trong sổ bán, IMEI và tên, số điện thoại của khách. |
| dev_014 | 3 | adjustment_links | ignored | Cửa hàng điện thoại gửi các sổ tự ghi trên Excel (mục File): sổ bán hàng (sheet `Ghi tắt` và mỗi tháng một sheet) và các sổ phụ: sổ thu máy cũ một file; sổ nợ, sổ góp, sổ bảo hành chung một file, mỗi sổ một sheet. Các sổ nối với nhau qua số thứ tự đơn trong sổ bán, IMEI và tên, số điện thoại của khách. |
| dev_014 | 3 | name_joins | implemented | Cửa hàng điện thoại gửi các sổ tự ghi trên Excel (mục File): sổ bán hàng (sheet `Ghi tắt` và mỗi tháng một sheet) và các sổ phụ: sổ thu máy cũ một file; sổ nợ, sổ góp, sổ bảo hành chung một file, mỗi sổ một sheet. Các sổ nối với nhau qua số thứ tự đơn trong sổ bán, IMEI và tên, số điện thoại của khách. |
| dev_014 | 3 | ledger_semantics | partial | Cửa hàng điện thoại gửi các sổ tự ghi trên Excel (mục File): sổ bán hàng (sheet `Ghi tắt` và mỗi tháng một sheet) và các sổ phụ: sổ thu máy cũ một file; sổ nợ, sổ góp, sổ bảo hành chung một file, mỗi sổ một sheet. Các sổ nối với nhau qua số thứ tự đơn trong sổ bán, IMEI và tên, số điện thoại của khách. |
| dev_014 | 11 | dates | implemented | - Dữ liệu có đến hết 30/09/2026. |
| dev_014 | 12 | grain | implemented | - **Đơn**: các dòng cùng **STT** là một đơn; khách, bớt, khách trả, ghi chú của đơn lặp lại ở mọi dòng của đơn. |
| dev_014 | 13 | row_kinds | partial | - **Đơn khách trả lại**: **Ghi chú** của đơn ghi khách trả lại. |
| dev_014 | 14 | grain | partial | - **Tiền khách trả**: **Khách trả** là số tiền khách trả cho cả đơn (không phải của dòng), đã bớt và đã trừ tiền thu máy cũ; ô bớt, thu máy cũ để trống là không có khoản đó. |
| dev_014 | 14 | adjustment_links | ignored | - **Tiền khách trả**: **Khách trả** là số tiền khách trả cho cả đơn (không phải của dòng), đã bớt và đã trừ tiền thu máy cũ; ô bớt, thu máy cũ để trống là không có khoản đó. |
| dev_014 | 15 | alias_tables | ignored | - **Ghi tắt, loại hàng**: sheet `Ghi tắt` cho tên đầy đủ và loại hàng (máy mới, máy cũ, phụ kiện) của từng cách ghi tắt. Máy có IMEI (**IMEI**), phụ kiện không. |
| dev_014 | 16 | adjustment_links | ignored | - **Thu máy cũ**: sổ thu máy cũ ghi máy khách đưa, giá thu (**Giá thu**) trừ vào tiền đơn có số thứ tự **Trừ vào (STT sổ bán)** ở sổ bán; **Khách trả** ở sổ bán đã trừ khoản này. |
| dev_014 | 17 | grain | partial | - **Sổ nợ**: chỉ đơn khách còn nợ sau lúc mua, trừ đơn trả góp (ở sổ góp). Dòng đầu mỗi đơn ghi ngày mua, khách, **Nợ** là số còn nợ sau khi trả lúc mua. Các lần khách trả sau đó ghi ở **Đã trả**, **Ngày trả**: lần đầu ngay ở dòng đầu đơn, mỗi lần sau một dòng riêng. **Ghi chú** ghi số thứ tự đơn ở sổ bán. Đơn ghi nợ vẫn ghi đủ ở sổ bán, **Khách trả** là tiền cả đơn. |
| dev_014 | 17 | adjustment_links | ignored | - **Sổ nợ**: chỉ đơn khách còn nợ sau lúc mua, trừ đơn trả góp (ở sổ góp). Dòng đầu mỗi đơn ghi ngày mua, khách, **Nợ** là số còn nợ sau khi trả lúc mua. Các lần khách trả sau đó ghi ở **Đã trả**, **Ngày trả**: lần đầu ngay ở dòng đầu đơn, mỗi lần sau một dòng riêng. **Ghi chú** ghi số thứ tự đơn ở sổ bán. Đơn ghi nợ vẫn ghi đủ ở sổ bán, **Khách trả** là tiền cả đơn. |
| dev_014 | 17 | ledger_semantics | partial | - **Sổ nợ**: chỉ đơn khách còn nợ sau lúc mua, trừ đơn trả góp (ở sổ góp). Dòng đầu mỗi đơn ghi ngày mua, khách, **Nợ** là số còn nợ sau khi trả lúc mua. Các lần khách trả sau đó ghi ở **Đã trả**, **Ngày trả**: lần đầu ngay ở dòng đầu đơn, mỗi lần sau một dòng riêng. **Ghi chú** ghi số thứ tự đơn ở sổ bán. Đơn ghi nợ vẫn ghi đủ ở sổ bán, **Khách trả** là tiền cả đơn. |
| dev_014 | 18 | grain | partial | - **Sổ góp**: mỗi đơn trả góp có dòng đầu ghi ngày mua, số thứ tự đơn ở sổ bán, khách, máy, **Giá** là tiền cả đơn, **Trả trước** là tiền trả lúc mua, còn lại chia đều **Số kỳ** kỳ, mỗi kỳ **Góp/tháng**. Kỳ thứ nhất có hạn vào ngày **Hạn góp (ngày)** của tháng ngay sau tháng mua, hạn kỳ sau là cùng ngày tháng kế tiếp. Mỗi lần khách góp ghi **Ngày góp**, **Đã góp**: lần đầu ở dòng đầu đơn, mỗi lần sau một dòng có **STT**. Đơn trả góp vẫn ghi đủ giá ở sổ bán. |
| dev_014 | 18 | adjustment_links | ignored | - **Sổ góp**: mỗi đơn trả góp có dòng đầu ghi ngày mua, số thứ tự đơn ở sổ bán, khách, máy, **Giá** là tiền cả đơn, **Trả trước** là tiền trả lúc mua, còn lại chia đều **Số kỳ** kỳ, mỗi kỳ **Góp/tháng**. Kỳ thứ nhất có hạn vào ngày **Hạn góp (ngày)** của tháng ngay sau tháng mua, hạn kỳ sau là cùng ngày tháng kế tiếp. Mỗi lần khách góp ghi **Ngày góp**, **Đã góp**: lần đầu ở dòng đầu đơn, mỗi lần sau một dòng có **STT**. Đơn trả góp vẫn ghi đủ giá ở sổ bán. |
| dev_014 | 18 | ledger_semantics | partial | - **Sổ góp**: mỗi đơn trả góp có dòng đầu ghi ngày mua, số thứ tự đơn ở sổ bán, khách, máy, **Giá** là tiền cả đơn, **Trả trước** là tiền trả lúc mua, còn lại chia đều **Số kỳ** kỳ, mỗi kỳ **Góp/tháng**. Kỳ thứ nhất có hạn vào ngày **Hạn góp (ngày)** của tháng ngay sau tháng mua, hạn kỳ sau là cùng ngày tháng kế tiếp. Mỗi lần khách góp ghi **Ngày góp**, **Đã góp**: lần đầu ở dòng đầu đơn, mỗi lần sau một dòng có **STT**. Đơn trả góp vẫn ghi đủ giá ở sổ bán. |
| dev_014 | 19 | grain | partial | - **Sổ bảo hành**: mỗi lần khách mang máy tới bảo hành một dòng (**Ngày nhận**), máy nhận theo **IMEI**; một máy có thể tới nhiều lần. **Máy** ghi dòng máy (không ghi dung lượng, màu; máy mới và máy cũ cùng dòng ghi như nhau). Bảo hành không thu tiền, không phải đơn bán. |
| dev_014 | 19 | row_kinds | partial | - **Sổ bảo hành**: mỗi lần khách mang máy tới bảo hành một dòng (**Ngày nhận**), máy nhận theo **IMEI**; một máy có thể tới nhiều lần. **Máy** ghi dòng máy (không ghi dung lượng, màu; máy mới và máy cũ cùng dòng ghi như nhau). Bảo hành không thu tiền, không phải đơn bán. |
| dev_014 | 19 | ledger_semantics | partial | - **Sổ bảo hành**: mỗi lần khách mang máy tới bảo hành một dòng (**Ngày nhận**), máy nhận theo **IMEI**; một máy có thể tới nhiều lần. **Máy** ghi dòng máy (không ghi dung lượng, màu; máy mới và máy cũ cùng dòng ghi như nhau). Bảo hành không thu tiền, không phải đơn bán. |

Implementation and limitations:

- grain: partial. Order headers and receipt totals already deduplicate; arbitrary extra-column grains are not represented.
- row_kinds: partial. Legacy return/status and non-goods heuristics exist; README rules, inheritance from later goods and furniture kinds are not represented.
- alias_tables: ignored. Catalogue aliases exist, but no declared cross-table nickname/abbreviation join.
- multi_value_columns: partial. Catalogue aliases split; job/service cells lack declared count explosion. Ingredient full-string matching remains intentional.
- composite_columns: ignored. No declared component extraction.
- adjustment_links: ignored. No declared cross-ledger already-net contract; standard payment ledgers already exist.
- name_joins: implemented. Canonical name enrichment/resolver, with ambiguity retained.
- units: implemented. Mapped conversions, README equations, base quantities; dependent on cached mapping quality.
- dates: implemented. Profile boundaries, source dates, stock dates, invoice headers; dependent on mapping quality.
- ledger_semantics: partial. Standard debt/payment/lot/price measures exist; arbitrary schedules and commissions remain unmodeled.
- column_mapping: mapped-or-extra. Canonical fields execute; extra columns are preserved without implied domain semantics.
