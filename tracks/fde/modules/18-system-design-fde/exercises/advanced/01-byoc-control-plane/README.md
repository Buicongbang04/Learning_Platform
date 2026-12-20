---
title: "BYOC: tách control plane và data plane"
level: advanced
services: []
files:
  - path: starter/byoc-design.md
    note: Khung design doc; bạn viết vào đây
run: []
---

## Mục tiêu

Khách bán lẻ (hư cấu) muốn sản phẩm chạy trong tài khoản AWS của họ (BYOC) nhưng không muốn vận hành. Nhà cung cấp phải
vận hành 40 khách như vậy mà không giữ chìa khoá nhà của khách nào. Bài này thiết kế ranh giới giữa control plane (của nhà
cung cấp) và data plane (trong tài khoản khách).

## Đề bài

Viết `starter/byoc-design.md`, trả lời:

1. Thành phần nào ở control plane (tài khoản nhà cung cấp), thành phần nào ở data plane (tài khoản khách); dữ liệu nào được
   phép đi qua ranh giới (metric, log đã che, phiên bản) và dữ liệu nào không bao giờ (tài liệu, câu hỏi, embedding).
2. Kênh điều khiển: data plane **kéo** lệnh từ control plane hay control plane **đẩy** vào; quyền nào nhà cung cấp có trong
   tài khoản khách (cross-account role, ExternalId, permission boundary), quyền nào khách giữ riêng.
3. Cập nhật: canary qua 40 khách, quay lui, khách xin hoãn.
4. Kênh điều khiển đứt 24 giờ: data plane làm gì, người dùng thấy gì.
5. Kiểm toán: khách thấy được mọi hành động của nhà cung cấp trong tài khoản họ bằng cách nào.
6. Chi phí hạ tầng trong tài khoản khách: ai trả, ai tối ưu.

Có sơ đồ (mermaid hoặc tương đương). Tối đa khoảng 4 trang.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Ranh giới dữ liệu | Liệt kê rõ dữ liệu được ra và không bao giờ ra |
| Kênh kéo | Data plane gọi ra, không cổng vào; lệnh có chữ ký |
| Quyền tối thiểu | ExternalId mỗi khách, permission boundary của khách, phiên ngắn, break-glass có duyệt |
| Độc lập khi mất kết nối | Data plane chạy tiếp, nêu người dùng thấy gì |
| Kiểm toán | Hành động của nhà cung cấp có vết trong tài khoản khách (CloudTrail, log của agent) |
| Phát hành | Canary qua nhiều khách, tự dừng, quay lui theo khách, khách hoãn được |

## Gợi ý

### Gợi ý 1

Kéo (data plane hỏi "có lệnh gì cho tôi không?") nghĩa là khách không phải mở cổng vào nào, và khách có thể cắt bằng một
luật tường lửa ra.

### Gợi ý 2

Module 19 (Cloud và IaC) dựng thật cặp role vendor/customer trên LocalStack; ở đây chỉ cần thiết kế.
