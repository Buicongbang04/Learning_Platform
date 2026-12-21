---
title: "Cặp role vendor và customer trên hai account"
level: basic
services: []
files:
  - path: starter/roles/main.tf
    note: Bốn tài nguyên IAM bạn viết
  - path: starter/roles/trust_policy.json
    note: Trust policy của role trong account khách (template)
  - path: starter/roles/vendor_assume.json
    note: Policy của role triển khai bên nhà cung cấp (template)
  - path: starter/roles/boundary.json
    note: Permission boundary của khách (đã có)
  - path: starter/roles/providers.tf
    note: Hai provider aws.vendor và aws.customer (đã có)
  - path: starter/roles/variables.tf
    note: Biến (đã có)
  - path: starter/roles/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_vendor_customer_roles.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c1-aws-byoc/exercises/basic/03-vendor-customer-roles -q
---

## Mục tiêu

Module 19 dựng role trong account khách và đọc boundary của khách, từng nửa một. Ở account thật, AssumeRole chéo account cần
**cả hai phía** cho phép: trust policy bên khách và identity policy bên nhà cung cấp. Bài này dựng trọn chuỗi: role triển khai
bên nhà cung cấp, role truy cập bên khách mang boundary, và hai policy nối chúng, không rộng hơn một ARN.

## Đề bài

Trong `starter/roles/` (hai provider `aws.vendor`, `aws.customer` đã khai):

1. `aws_iam_role.deployer` (vendor): tên chứa `var.run_id`, trust cho chính account nhà cung cấp (người trong account đó
   assume qua SSO).
2. `aws_iam_policy.boundary` (customer): nội dung `boundary.json`, giả lập boundary mà Ban An ninh của khách giữ.
3. `aws_iam_role.vendor_access` (customer): tên chứa `var.run_id`, `max_session_duration ≤ 3600`,
   `permissions_boundary` là policy ở bước 2, trust từ `templatefile("trust_policy.json", { vendor_role_arn, external_id })`.
4. `aws_iam_role_policy.deployer_assume` (vendor, gắn vào role bước 1): từ `templatefile("vendor_assume.json",
   { customer_role_arn })`.
5. Output `customer_role_arn`, `deployer_role_arn`.

`trust_policy.json`: Principal là **đúng ARN role triển khai** (`${vendor_role_arn}`), không phải cả account; chỉ
`sts:AssumeRole`; điều kiện `sts:ExternalId` = `${external_id}`. `vendor_assume.json`: chỉ `sts:AssumeRole` trên
`${customer_role_arn}`.

## Tiêu chí đạt

`tests/test_vendor_customer_roles.py`:

- `test_trust_policy_rules`: trust (điền ARN và ExternalId thử) qua `fdecloud.iam_problems(kind="trust")`, Principal đúng
  role triển khai, ExternalId lấy từ biến.
- `test_vendor_side_allows_only_this_customer_role`: policy bên nhà cung cấp qua lint, cho AssumeRole vào đúng role của
  khách và không role nào khác (luật `fdecloud.allowed`).
- `test_offline_plan_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock hai provider, ARN
  giả mang số account) kiểm mọi ý ở trên; `secret_problems` rỗng.
- `test_live_assume_chain` (cloud thật, mặc định SKIP; cần thêm `FDE_AWS_CUSTOMER_PROFILE`): apply trên hai account, assume
  role triển khai, thử vào role khách **không** ExternalId (phải bị từ chối) rồi có ExternalId (phải được), destroy,
  `leftovers` rỗng ở cả hai account. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Principal là cả account (`arn:aws:iam::111111111111:root`) nghĩa là **mọi** danh tính bên nhà cung cấp có quyền
`sts:AssumeRole` đều vào được. Trỏ đúng ARN role thu hẹp xuống một role, và CloudTrail của khách ghi tên role đó.

### Gợi ý 2

Hai policy tham chiếu chéo nhau (trust cần ARN role triển khai, policy triển khai cần ARN role khách) nhưng không thành vòng:
policy là tài nguyên riêng (`aws_iam_role_policy`), tạo sau cả hai role.
