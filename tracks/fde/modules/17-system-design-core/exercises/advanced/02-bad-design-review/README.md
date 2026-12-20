---
title: "Mổ xẻ một design tệ của nhà thầu cũ"
level: advanced
services: []
files:
  - path: starter/vendor-design.md
    note: Thiết kế cần nhận xét (hư cấu)
  - path: starter/review.md
    note: Khung nhận xét; bạn viết vào đây
run: []
---

## Mục tiêu

FDE hay được gọi tới để cứu một hệ thống người khác dựng. Kỹ năng ở đây không phải chê, mà là chỉ ra vấn đề **theo mức
độ** với con số, đề xuất thay thế, và lộ trình chuyển không làm dừng việc kinh doanh của khách.

## Đề bài

Đọc `starter/vendor-design.md` (chuỗi bán lẻ hư cấu, 300 cửa hàng). Viết `starter/review.md`:

1. **Tóm tắt** 5 câu cho giám đốc vận hành: rủi ro lớn nhất là gì, cần làm gì trước.
2. **Vấn đề**: mỗi vấn đề có mức (nghiêm trọng / cao / trung bình), con số minh hoạ (ước lượng tải, dung lượng, thời gian
   khôi phục) và hậu quả cho khách.
3. **Thiết kế thay thế** có sơ đồ.
4. **Lộ trình** chuyển đổi theo bước, mỗi bước có cách quay lui.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Bắt vấn đề | Nêu ít nhất 6/7 vấn đề trên |
| Ước lượng | Ước lượng tải của bước 1 và 2 bằng con số (dòng/phút cuối ngày) |
| Mức độ | Xếp mức có lý do, nghiêm trọng là những gì gây mất dữ liệu hay sập |
| Thay thế | Thiết kế mới giải quyết mọi vấn đề nghiêm trọng, có idempotency và retry có backoff |
| Lộ trình | Chạy song song, thí điểm, có cách quay lui ở mỗi bước |
| Giọng văn | Viết cho khách, không công kích nhà thầu cũ, mở đầu bằng điều cần làm |

## Gợi ý

### Gợi ý 1

Ước lượng bước 1: mỗi phút, 300 cửa hàng gửi toàn bộ đơn trong ngày. Cuối ngày một cửa hàng có bao nhiêu đơn, và trung
tâm phải xoá rồi chèn lại bao nhiêu dòng mỗi phút?

### Gợi ý 2

Thử lại ngay lập tức 100 lần khi trung tâm đang quá tải thì điều gì xảy ra với trung tâm?
