---
title: "Module customer-env dùng lại cho nhiều khách, state tách theo khách"
level: intermediate
services: []
files:
  - path: starter/modules/customer-env/versions.tf
    note: Provider ghim (đã có)
  - path: starter/modules/customer-env/variables.tf
    note: Biến customer, tags (đã có)
  - path: starter/modules/customer-env/main.tf
    note: Bạn viết module
  - path: starter/envs/acme/main.tf
    note: Bạn viết cấu hình root cho khách acme
  - path: starter/envs/beta/main.tf
    note: Bạn viết cấu hình root cho khách beta
  - path: starter/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider chạy module cho hai khách
  - path: tests/test_customer_env_module.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/19-cloud-iac/exercises/intermediate/01-customer-env-module -q
---

## Mục tiêu

Khách thứ hai đến, rồi thứ năm. Chép thư mục OpenTofu của khách đầu rồi sửa tên là cách nhanh nhất để policy của khách này
trỏ nhầm sang bucket của khách kia, hay hai khách dùng chung một tệp state. Bài này viết một **module** dùng lại cho mọi
khách, mỗi khách một cấu hình root và một key state riêng.

## Đề bài

**Module `starter/modules/customer-env/`** (đã có `versions.tf`, `variables.tf` với `customer` có kiểm hợp lệ và `tags`).
Viết `main.tf` với đúng các địa chỉ:

- `aws_s3_bucket.docs`, tên `"${var.customer}-quillo-docs"`;
- `aws_kms_key.docs` (bật xoay khoá) và một alias `alias/${var.customer}-quillo`;
- `aws_iam_role.app`, tên `"${var.customer}-quillo-app"` (trust `ec2.amazonaws.com`), với một policy inline
  `aws_iam_role_policy.app` cho phép: `s3:ListBucket` trên bucket, `s3:GetObject`/`s3:PutObject` dưới `quillo/*` của bucket,
  `kms:Decrypt`/`kms:GenerateDataKey` trên khoá. **Mọi** `Resource` của policy phải là ARN của chính bucket hay khoá do module
  tạo (tham chiếu thuộc tính, không ghi tay). Tên policy inline tuỳ bạn; test live đọc nó bằng `list_role_policies`.
- Output `bucket`, `key_arn`, `role_name`, `policy_json` (chuỗi JSON của policy).

**Hai cấu hình root** `starter/envs/acme/main.tf` và `starter/envs/beta/main.tf`, mỗi tệp:

- gọi module bằng `source = "../../modules/customer-env"` với `customer = "<tên khách>"`;
- có `backend "s3"` với `key` **riêng** cho khách và chứa tên khách (vd. `customers/acme/terraform.tfstate`);
- cấu hình provider bằng `profile` (tên profile riêng của khách), không có `access_key`/`secret_key`;
- không nhắc tới tên khách còn lại.

Giá trị theo khách nằm thẳng trong `main.tf` của từng root, không trong `.tfvars`: `.gitignore` của bài chặn `*.tfvars` (có
thể chứa secret), và tên khách không phải secret.

## Tiêu chí đạt

`tests/test_customer_env_module.py`:

- `test_module_offline_for_two_customers`: `fdecloud.static_check` trên module với `tests/fixtures/grader.tftest.hcl` (mock
  provider, không mạng): chạy cho `acme` và `beta`, tên đúng, mọi `Resource` của policy là bucket hay khoá của chính module,
  policy của acme không nhắc beta và ngược lại, không wildcard toàn phần, tên khách sai dạng bị từ chối, policy gắn vào
  role đúng bằng nội dung của output `policy_json`.
- `test_env_root_uses_module[acme|beta]`, `test_state_split_per_customer`, `test_no_secrets_in_tree`.
- `test_env_root_offline[acme|beta]`: mỗi root có `profile`, rồi `fdecloud.static_check` (fmt, `init -backend=false`,
  validate) trên bản chép của root kèm module.
- `test_live_two_customers_isolated` (cần `localstack-devops`, không có thì SKIP): apply module cho hai khách trên LocalStack,
  role mỗi khách có đúng một policy inline, và policy đó không trỏ tài nguyên khách kia. Tên khách trong test có tiền tố
  của lần chạy (`devops-ex-<id>-a`, `-b`) để dọn được.

## Gợi ý

### Gợi ý 1

`"${aws_s3_bucket.docs.arn}/quillo/*"` cho tài nguyên đối tượng; `aws_s3_bucket.docs.arn` cho `ListBucket`.

### Gợi ý 2

Với 20 khách, nghĩ trước: một backend chung có `key` theo khách, hay mỗi khách một bucket state trong chính account của
họ? Bài advanced 02 hỏi đúng câu này.
