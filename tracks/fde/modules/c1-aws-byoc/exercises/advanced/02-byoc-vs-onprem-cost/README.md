---
title: "Chi phí BYOC so với on-prem, từ số của M13"
level: advanced
services: []
files:
  - path: starter/comparison.md
    note: Bảng so sánh và khuyến nghị bạn viết
run: []
---

## Mục tiêu

Phòng Tài chính của khách capstone hỏi: chạy quillo trên AWS của chính họ (BYOC) thay cho máy trong phòng máy thì rẻ hơn
hay đắt hơn trong 3 năm? Bài này trả lời bằng số của báo cáo ROI M13 và bảng giá cloud, có nêu giả định yếu nhất.

## Đề bài

Viết `starter/comparison.md`:

1. Lấy từ `reports/roi.md` của capstone (M13): `hardware_cost`, `hardware_life_years`, `operations_per_year`, `years`, và
   `tokens_per_s` của M05.
2. Dựng cấu hình cloud tương đương (loại máy, giờ chạy mỗi tháng, endpoint, ổ, sao lưu) và tính chi phí năm bằng bảng giá có
   ngày và nguồn, quy đổi sang đồng theo một tỉ giá ghi rõ.
3. Bảng 3 năm: on-prem (khấu hao, vận hành) và BYOC (máy, endpoint, ổ, sao lưu, phần vận hành còn lại), cùng đơn vị.
4. Hai kịch bản: chạy 24/7 và chạy giờ hành chính (tắt đêm, cuối tuần).
5. Khuyến nghị một đoạn và giả định làm đổi kết luận.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Nguồn số | Mọi số on-prem lấy từ báo cáo M13 có trích khoá, mọi số cloud có đơn giá, ngày và nguồn |
| Tương đương | Cấu hình cloud cho cùng năng lực (tokens/s, RAM), nêu cách suy ra |
| Đủ dòng | BYOC tính cả endpoint, ổ, sao lưu và phần vận hành không biến mất khi lên cloud |
| Hai kịch bản | Có 24/7 và giờ hành chính, thấy rõ chênh lệch |
| Cùng đơn vị | Hai bên cùng đơn vị tiền và cùng kỳ 3 năm, tỉ giá ghi rõ |
| Giả định yếu nhất | Nêu giả định làm đổi kết luận và ngưỡng của nó |

## Gợi ý

### Gợi ý 1

`hardware_cost` của M13 là phần nâng cấp RAM, không phải cả máy; nói rõ bạn so với cái gì.

### Gợi ý 2

Interface endpoint chạy 24/7 kể cả khi máy tắt đêm: đó là phần cố định của BYOC private.
