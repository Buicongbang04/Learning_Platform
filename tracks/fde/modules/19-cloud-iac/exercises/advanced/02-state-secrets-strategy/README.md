---
title: "Chiến lược state và secret cho 20 khách BYOC"
level: advanced
services: []
files:
  - path: starter/strategy.md
    note: Khung tài liệu; bạn viết vào đây
run: []
---

## Mục tiêu

Nhà cung cấp đã có 20 khách BYOC. State OpenTofu của cả 20 nằm trong một bucket, vài khách còn mật khẩu database trong
`terraform.tfvars` trên máy một kỹ sư, và lần trước hai người apply cùng lúc làm hỏng state của một khách. Bài này viết chiến
lược state và secret để CTO duyệt.

## Đề bài

Viết `starter/strategy.md` (3–5 trang):

1. Rủi ro hiện tại, mỗi rủi ro có hậu quả cụ thể (state chứa secret dạng rõ, một bucket là vùng nổ chung, không khoá state).
2. State: đặt ở account nhà cung cấp hay account khách, mã hoá bằng khoá của ai, IAM theo tiền tố, khoá state
   (`use_lockfile`), versioning và khôi phục.
3. Secret: không vào tfvars hay state nếu tránh được (sinh trong account khách, giữ ở Secrets Manager/SSM của khách, ứng dụng
   đọc lúc chạy), `sensitive = true`, xoay định kỳ.
4. Quy trình apply: CI với role riêng mỗi khách, plan được duyệt, không ai apply từ máy cá nhân.
5. Xử lý sự cố: lộ state, mất state (import lại), khoá kẹt.
6. Lộ trình chuyển 20 khách không gián đoạn.

## Tiêu chí đạt

Bài advanced không có test. Tự chấm (hoặc nhờ người khác chấm) theo rubric dưới đây, chép nguyên văn từ `SOLUTION.md` của
bài: 6 mục, đạt khi ≥ 4.

| Mục | Đạt khi |
| --- | --- |
| Vùng nổ | State của một khách lộ không làm lộ state khách khác (tách bucket, tiền tố IAM hay khoá KMS riêng) |
| Secret ngoài state | Secret sinh và giữ trong account khách; nêu rõ secret nào buộc phải còn trong state và cách giảm thiểu |
| Khoá và khôi phục | Có khoá state, versioning, và quy trình khôi phục đã diễn tập |
| Quy trình apply | Apply chỉ qua CI với quyền theo khách và plan được duyệt |
| Sự cố | Có kế hoạch cho lộ state, mất state, khoá kẹt |
| Lộ trình | Chuyển từng khách, có cách quay lui, không dừng dịch vụ |

## Gợi ý

### Gợi ý 1

Nhiều tài nguyên (vd. `aws_db_instance` với `password`) buộc giá trị vào state. Tránh bằng cách để dịch vụ tự sinh và giữ
mật khẩu (`manage_master_user_password`) hoặc sinh bên ngoài OpenTofu.
