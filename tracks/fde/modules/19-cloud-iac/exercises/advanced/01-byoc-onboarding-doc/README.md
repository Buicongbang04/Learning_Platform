---
title: "Tài liệu onboarding BYOC cho Ban An ninh của khách"
level: advanced
services: []
files:
  - path: starter/onboarding.md
    note: Khung tài liệu; bạn viết vào đây
run: []
---

## Mục tiêu

Trước khi bất kỳ dòng OpenTofu nào chạy trong account của khách, Ban An ninh của họ đọc một tài liệu và quyết định có cho
hay không. Tài liệu đó quyết định dự án đi nhanh hay kẹt ba tháng. Bài này viết tài liệu onboarding BYOC cho khách bán lẻ
(hư cấu) dùng AWS, dựa trên những gì bạn đã dựng ở các bài basic và intermediate.

## Đề bài

Viết `starter/onboarding.md` (khoảng 3–5 trang), người đọc là trưởng Ban An ninh, không phải kỹ sư hạ tầng:

1. Liệt kê **chính xác** những gì nhà cung cấp có trong account khách: role nào, trust policy gì (kèm ExternalId), quyền gì,
   boundary nào, tài nguyên nào được tạo (VPC, endpoint, bucket, khoá), tag gì.
2. Những gì nhà cung cấp **không bao giờ** có: quyền IAM tổng, đọc dữ liệu ngoài phạm vi, đường ra internet, khoá dài hạn.
3. Các bước khách tự làm (tạo role bằng CloudFormation hay OpenTofu do nhà cung cấp đưa, đặt boundary, chia sẻ ARN), mỗi
   bước có cách kiểm.
4. Theo dõi (CloudTrail, cảnh báo khi role được assume ngoài giờ) và thu hồi quyền trong 5 phút.
5. Câu hỏi thường gặp của Ban An ninh, ít nhất 5 câu.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Chính xác | Liệt kê từng role, policy và tài nguyên bằng tên và ARN mẫu, không có "một số quyền cần thiết" |
| Ranh giới | Nêu rõ điều không bao giờ có, và cơ chế kỹ thuật bảo đảm (boundary, không IGW/NAT, không access key) |
| Bước của khách | Mỗi bước có lệnh hay thao tác cụ thể và cách khách tự kiểm kết quả |
| Theo dõi | Có cách thấy mọi lần nhà cung cấp assume role và cảnh báo bất thường |
| Thu hồi | Thu hồi được trong vài phút, không cần nhà cung cấp hợp tác, và nêu hệ quả với dịch vụ |
| Người đọc | Viết cho người không phải kỹ sư hạ tầng: câu ngắn, giải thích thuật ngữ, có sơ đồ |

## Gợi ý

### Gợi ý 1

Ban An ninh tin thứ họ tự kiểm được: mỗi khẳng định nên kèm cách kiểm ("xem trust policy của role `vnd-access` trong IAM
console, phải có điều kiện `sts:ExternalId`").
