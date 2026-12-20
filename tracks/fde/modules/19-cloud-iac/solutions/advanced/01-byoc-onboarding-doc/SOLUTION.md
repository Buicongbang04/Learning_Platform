# Lời giải: tài liệu onboarding BYOC

## Hướng làm

- **Có trong account khách:** role `vnd-access` (trust account nhà cung cấp, `sts:ExternalId` riêng, phiên tối đa 1 giờ),
  permission policy của role triển khai (chỉ tạo role `vnd-*` có boundary `vnd-boundary`, chỉ tạo VPC, endpoint, bucket,
  khoá mang tag `fde-vendor=quillo`), role ứng dụng `vnd-acme-quillo-app` với quyền ở bài basic 02 và boundary.
- **Không bao giờ có:** `iam:*` ngoài phạm vi `vnd-*`, đọc bucket không mang tag, internet gateway hay NAT, access key dài
  hạn (mọi truy cập qua assume role, có hạn).
- **Bước của khách:** chạy stack (CloudFormation hay OpenTofu nhà cung cấp đưa, có checksum), tạo boundary do Ban An ninh giữ,
  gửi ARN role, nhận ExternalId qua kênh riêng; kiểm bằng IAM Access Analyzer và bằng tay.
- **Theo dõi:** CloudTrail tổ chức, EventBridge rule bắt `AssumeRole` vào `vnd-access`, cảnh báo ngoài cửa sổ bảo trì.
- **Thu hồi:** sửa trust policy (bỏ account nhà cung cấp) hay gắn policy deny-all vào role: hiệu lực trong vài phút, ứng
  dụng vẫn chạy nhưng nhà cung cấp mất khả năng vận hành và cập nhật.

## Rubric (6 mục, đạt khi ≥ 4)

| Mục | Đạt khi |
| --- | --- |
| Chính xác | Liệt kê từng role, policy và tài nguyên bằng tên và ARN mẫu, không có "một số quyền cần thiết" |
| Ranh giới | Nêu rõ điều không bao giờ có, và cơ chế kỹ thuật bảo đảm (boundary, không IGW/NAT, không access key) |
| Bước của khách | Mỗi bước có lệnh hay thao tác cụ thể và cách khách tự kiểm kết quả |
| Theo dõi | Có cách thấy mọi lần nhà cung cấp assume role và cảnh báo bất thường |
| Thu hồi | Thu hồi được trong vài phút, không cần nhà cung cấp hợp tác, và nêu hệ quả với dịch vụ |
| Người đọc | Viết cho người không phải kỹ sư hạ tầng: câu ngắn, giải thích thuật ngữ, có sơ đồ |
