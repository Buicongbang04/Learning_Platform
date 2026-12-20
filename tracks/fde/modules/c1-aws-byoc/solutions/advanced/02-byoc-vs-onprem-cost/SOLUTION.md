# Lời giải: BYOC so với on-prem

## Hướng làm

Từ M13: `hardware_cost` 250 triệu đồng khấu hao 5 năm, `operations_per_year` 60 triệu đồng, mô hình 3 năm; M05 đo 47 tokens/s
với `llm-small` trên 2 vCPU. Cấu hình cloud tương đương: một máy 2–4 vCPU, 8–16 GiB RAM (ví dụ `t3.xlarge`), bốn interface
endpoint, ổ gp3, snapshot hằng ngày. Chạy 24/7 máy khoảng 0,17 USD/giờ, endpoint 0,08 USD/giờ cố định: tầm 2.200 USD/năm.
Giờ hành chính (khoảng 250 giờ/tháng) giảm phần máy còn khoảng một phần ba, nhưng endpoint vẫn chạy cả tháng (hay phải dựng
lại mỗi ngày). Phần vận hành không biến mất: vẫn có giờ của IT khách cho quyền, budget, vá AMI.

Kết luận thường gặp: với một site nhỏ đã có phòng máy, on-prem rẻ hơn trong 3 năm; BYOC thắng khi khách không có chỗ đặt máy,
cần GPU theo đợt, hay muốn tắt được cả hệ thống. Giả định yếu nhất là tỉ giá và giờ chạy thật mỗi tháng.

## Rubric

6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Nguồn số | Mọi số on-prem lấy từ báo cáo M13 có trích khoá, mọi số cloud có đơn giá, ngày và nguồn |
| Tương đương | Cấu hình cloud cho cùng năng lực (tokens/s, RAM), nêu cách suy ra |
| Đủ dòng | BYOC tính cả endpoint, ổ, sao lưu và phần vận hành không biến mất khi lên cloud |
| Hai kịch bản | Có 24/7 và giờ hành chính, thấy rõ chênh lệch |
| Cùng đơn vị | Hai bên cùng đơn vị tiền và cùng kỳ 3 năm, tỉ giá ghi rõ |
| Giả định yếu nhất | Nêu giả định làm đổi kết luận và ngưỡng của nó |
