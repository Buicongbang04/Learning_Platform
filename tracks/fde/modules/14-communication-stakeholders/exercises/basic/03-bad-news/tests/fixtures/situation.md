# Tình huống: kết quả kiểm thử an toàn trước go-live

Tình huống, người, công ty và số liệu đều hư cấu. Cùng số liệu dạng máy đọc được ở `facts.yaml`.

Bệnh viện Đa khoa An Phước sắp đưa trợ lý tra cứu hợp đồng (quillo) vào dùng cho 14 người của Phòng Vật tư. Ngày go-live
đã thống nhất là **thứ Hai 07/12/2026**; bà Trần Thị Hạnh, Phó Giám đốc, đã báo ngày này với Ban Giám đốc.

Thứ Sáu 20/11/2026, Công ty An ninh mạng Thái Sơn (đơn vị bệnh viện thuê kiểm thử xâm nhập) gửi báo cáo: hai lỗi **mức
cao**, cả hai nằm trong quillo, sản phẩm của công ty bạn:

1. Phiên đăng nhập trên giao diện web không hết hạn, kể cả sau nhiều ngày không dùng.
2. Trang tải tài liệu lên nhận mọi loại tệp, kể cả tệp chạy được.

Quy chế an toàn thông tin của bệnh viện: hệ thống có lỗi mức cao chỉ được đưa vào dùng khi lỗi đã sửa **và** đơn vị kiểm
thử kiểm lại đạt. Chị Vũ Ngọc Lan (an toàn thông tin) xác nhận không có ngoại lệ.

Nhóm sản phẩm đã bắt đầu sửa từ sáng nay; bản vá xong ngày 01/12/2026. Hôm nay là thứ Hai 23/11/2026. Ba phương án:

| Phương án | Cách làm | Go-live | Chi phí phát sinh cho bệnh viện |
| --- | --- | --- | --- |
| A | Thái Sơn kiểm lại ở lịch trống gần nhất (10/12) | 14/12/2026 | 15.000.000 đồng (phí kiểm lại) |
| B | Thuê đơn vị khác kiểm lại gấp ngày 03/12 | 09/12/2026 | 48.000.000 đồng |
| C | Dùng lượt kiểm lại có sẵn trong hợp đồng với Thái Sơn, tháng 1 | 11/01/2027 | 0 đồng |

Thái Sơn giữ lịch 10/12 tới 17:00 thứ Tư **25/11/2026**; đơn vị ở phương án B cũng cần xác nhận trước giờ đó. Theo uỷ
quyền của Giám đốc, bà Hạnh duyệt khoản chi dưới 500 triệu đồng và chốt ngày go-live của dự án.

Trong lúc chờ, Phòng Vật tư vẫn rà hợp đồng bằng tay, như trước dự án.
