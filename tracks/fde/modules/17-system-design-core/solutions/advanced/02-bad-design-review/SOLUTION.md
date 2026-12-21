# Lời giải: mổ xẻ design của nhà thầu cũ

## Bảy vấn đề

| # | Vấn đề | Mức | Con số, hậu quả |
| --- | --- | --- | --- |
| 1, 2 | Gửi lại toàn bộ đơn trong ngày mỗi phút; trung tâm xoá rồi chèn lại | Nghiêm trọng | Cuối ngày ~20.000 đơn/cửa hàng × 300 = 6 triệu dòng xoá và chèn **mỗi phút**; tải tăng dần trong ngày và sập vào giờ cao điểm. Giao dịch dài khoá bảng, dashboard treo |
| 3 | API và database chung một máy ảo, backup snapshot tuần | Nghiêm trọng | Một máy hỏng là mất dịch vụ; RPO tới 7 ngày đơn hàng |
| 4 | Thử lại ngay 100 lần | Cao | Khi trung tâm chậm, 300 cửa hàng × 100 lần là cơn bão retry (thundering herd) làm trung tâm không bao giờ hồi |
| 5 | Dashboard query thẳng bảng đơn, 200 người × mỗi 10 giây | Cao | 20 truy vấn tổng hợp/giây trên bảng đang bị xoá chèn; nên có bảng tổng hợp theo giờ cập nhật tăng dần |
| 6 | Tin mã cửa hàng trong body, không xác thực | Cao | Một máy trong VPN bị chiếm là sửa được doanh thu mọi cửa hàng |
| 7 | Dùng đồng hồ máy cửa hàng | Trung bình | Máy lệch giờ làm doanh thu rơi sai giờ; cần thời gian máy chủ nhận cùng thời gian cửa hàng |

## Thiết kế thay thế

Cửa hàng gửi **thay đổi** (đơn mới, đơn sửa) kèm mã đơn và số phiên bản, theo lô nhỏ; API upsert idempotent theo
`(cửa hàng, mã đơn, phiên bản)`; mỗi cửa hàng xác thực bằng chứng chỉ client hay token riêng; retry có backoff mũ và
jitter; database tách máy, có replica và backup liên tục (WAL); bảng tổng hợp theo giờ cập nhật khi nhận đơn, dashboard
đọc bảng đó (hoặc replica).

## Lộ trình

1. Backup liên tục và replica trước (giảm RPO ngay, không đụng cửa hàng).
2. API mới song song API cũ, nhận định dạng thay đổi; bật cho 5 cửa hàng thí điểm, so số liệu với API cũ một tuần.
3. Chuyển dần theo vùng; mỗi bước quay lui bằng cách bật lại script cũ (API cũ vẫn chạy).
4. Bỏ API cũ khi mọi cửa hàng đã chuyển và số liệu khớp 2 tuần.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Bắt vấn đề | Nêu ít nhất 6/7 vấn đề trên |
| Ước lượng | Ước lượng tải của bước 1 và 2 bằng con số (dòng/phút cuối ngày) |
| Mức độ | Xếp mức có lý do, nghiêm trọng là những gì gây mất dữ liệu hay sập |
| Thay thế | Thiết kế mới giải quyết mọi vấn đề nghiêm trọng, có idempotency và retry có backoff |
| Lộ trình | Chạy song song, thí điểm, có cách quay lui ở mỗi bước |
| Giọng văn | Viết cho khách, không công kích nhà thầu cũ, mở đầu bằng điều cần làm |
