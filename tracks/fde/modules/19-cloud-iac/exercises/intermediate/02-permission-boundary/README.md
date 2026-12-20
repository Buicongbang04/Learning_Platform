---
title: "Hiện trường: AccessDenied khi tạo role trong account của khách"
level: intermediate
services: []
files:
  - path: starter/role/role.tf
    note: Cấu hình role ứng dụng đang dùng (apply lỗi)
  - path: starter/role/app-policy.json
    note: Permission policy của quillo (bản của bài basic 02)
  - path: starter/role/providers.tf
    note: Provider (đã có)
  - path: starter/role/variables.tf
    note: Biến (đã có)
  - path: starter/role/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: tests/fixtures/it-ticket.md
    note: Ticket của Ban An ninh khách (hư cấu)
  - path: tests/fixtures/deployer-policy.json
    note: Quyền của role triển khai mà khách cấp
  - path: tests/fixtures/boundary.json
    note: Permission boundary do khách quản lý
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_permission_boundary.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/19-cloud-iac/exercises/intermediate/02-permission-boundary -q
---

## Mục tiêu

Cấu hình chạy tốt ở account thử nghiệm của bạn; sang account của khách thì `apply` dừng ở `AccessDenied`. Khách không coi
đó là sự cố mà là chính sách, và họ sẽ không nới. Bài này luyện đọc chính sách IAM của khách để tìm lý do, sửa cấu hình cho
khớp, và chứng minh ứng dụng **vẫn chạy được** với quyền thật còn lại.

## Đề bài

Đọc `tests/fixtures/it-ticket.md` và hai tệp chính sách đính kèm. Sửa `starter/role/` (`role.tf`, `app-policy.json`; được
thêm biến nếu cần) sao cho:

1. Role triển khai của bạn, với đúng `deployer-policy.json`, **được phép** tạo role ứng dụng (đọc kỹ Resource và Condition).
2. Quyền thật của role ứng dụng (permission policy **giao** với permission boundary) vẫn đủ cho quillo:

| Action | Resource |
| --- | --- |
| `s3:ListBucket` | `arn:aws:s3:::acme-quillo-docs` |
| `s3:GetObject`, `s3:PutObject` | `arn:aws:s3:::acme-quillo-docs/quillo/…` |
| `kms:Decrypt`, `kms:GenerateDataKey` | khoá `…key/1b2c3d4e-0000-4000-8000-acme00000001` |
| `ssm:GetParameter` | `arn:aws:ssm:ap-southeast-1:222222222222:parameter/vnd/quillo/acme/…` |
| `ssm:GetParametersByPath` | `arn:aws:ssm:ap-southeast-1:222222222222:parameter/vnd/quillo/acme` (ARN của chính đường dẫn) |

3. Không mở thêm: không đọc `finance/` của bucket hay bucket `acme-*` khác, không xoá đối tượng, không đọc tham số ngoài
   `/vnd/quillo/acme/` (kể cả `/vnd/quillo/beta/` và đường dẫn cha `/vnd/quillo`), không dùng khoá KMS khác, không quản trị
   khoá, không `iam:PassRole`; policy qua lint `fdecloud.iam_problems(kind="permission")`. Boundary của khách rộng hơn nhu cầu
   (`acme-*`, mọi khoá, `/vnd/*`), nên phần chặn này phải nằm trong policy của bạn.

`ssm:GetParametersByPath` được xét trên ARN của chính đường dẫn (`…parameter/vnd/quillo/acme`), `ssm:GetParameter` trên ARN
của từng tham số (`…parameter/vnd/quillo/acme/*`): policy cần cả hai.

Tên role mang `var.prefix` (test live đặt tiền tố của lần chạy vào đó để dọn được). Giữ địa chỉ `aws_iam_role.app` và
`aws_iam_role_policy.app`; policy inline vẫn đọc từ `app-policy.json`. Bộ đánh giá
`fdecloud.allowed(..., boundary=...)` không đọc `Condition` trong `app-policy.json` (dùng thì test fail kèm lý do).

## Tiêu chí đạt

`tests/test_permission_boundary.py`:

- `test_effective_permissions_inside_boundary`: mọi ca ở bảng trên được phép khi tính cả boundary; các ca ở mục 3 bị từ chối;
  policy qua lint.
- `test_offline_plan_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock provider, không mạng)
  kiểm cấu hình role khớp chính sách của role triển khai; `secret_problems` rỗng.
- `test_live_role_created_with_boundary` (cần `localstack-devops`, không có thì SKIP): test tạo policy boundary từ
  `boundary.json` trong account thử, truyền ARN của nó qua `var.boundary_arn`, apply thật, rồi kiểm role mang đúng boundary đó.
  LocalStack bản community không thực thi IAM, nên quyền được chấm bằng bộ đánh giá ở trên. **Chưa kiểm trên LocalStack**:
  lúc dựng bài, mạng Docker của máy builder hỏng.

## Gợi ý

### Gợi ý 1

`AccessDenied` khi tạo role thường không phải "thiếu `iam:CreateRole`" mà là "có, nhưng chỉ trên một số ARN và với một điều
kiện". Đọc `Resource` và `Condition` của statement cho phép tạo role.

### Gợi ý 2

Sửa xong lỗi tạo role chưa phải là xong: boundary cắt quyền của role ứng dụng một cách im lặng. Đối chiếu từng dòng nhu cầu
với `boundary.json`.
