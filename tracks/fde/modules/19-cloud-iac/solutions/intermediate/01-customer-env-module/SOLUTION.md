# Lời giải: module customer-env dùng lại cho nhiều khách

Lời giải: `modules/customer-env/main.tf`, `envs/acme/main.tf`, `envs/beta/main.tf`.

## Hướng làm

- Mọi tên trong module suy ra từ `var.customer`; policy tham chiếu `aws_s3_bucket.docs.arn` và `aws_kms_key.docs.arn`, nên
  không thể trỏ nhầm sang khách khác.
- Policy dựng một lần trong `local.policy_json` (dùng cho cả `aws_iam_role_policy` và output), để test đọc đúng thứ được áp.
- Mỗi root: backend S3 chung bucket của nhà cung cấp, `key` theo khách, `use_lockfile = true` (khoá state bằng S3, không cần
  DynamoDB từ OpenTofu 1.10); provider dùng profile riêng của khách.

## Ở hiện trường

- Một bucket state chung tiện cho nhà cung cấp nhưng là "vùng nổ" chung: ai có quyền đọc bucket đọc được state (có secret)
  của mọi khách. Phương án chặt hơn: state nằm trong account của từng khách, hay bucket chung nhưng IAM theo tiền tố
  `customers/<tên>/` và mã hoá bằng khoá KMS của từng khách.
- Root mỏng (chỉ gọi module), mọi logic trong module có version (`?ref=v1.4.0` nếu module ở Git): nâng cấp từng khách một.

## Lỗi hay gặp

- Chép thư mục khách cũ, quên đổi một chỗ: policy beta trỏ bucket acme.
- Cùng `key` state cho hai khách: `apply` của khách sau xoá tài nguyên của khách trước.
- Ghi `access_key` trong provider.
- Phần live chưa kiểm trên LocalStack lúc dựng (mạng Docker của máy builder hỏng); phần offline đã kiểm.
