---
title: "Role chéo account: nhà cung cấp vào account của khách bằng ExternalId"
level: basic
services: []
files:
  - path: starter/role/providers.tf
    note: Hai provider alias vendor và customer (đã có)
  - path: starter/role/variables.tf
    note: Biến (đã có)
  - path: starter/role/role.tf
    note: Bạn viết role trong account khách
  - path: starter/role/trust_policy.json
    note: Bạn viết trust policy dạng template
  - path: starter/role/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider mà bộ chấm chép vào cấu hình của bạn
  - path: tests/test_cross_account_role.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/19-cloud-iac/exercises/basic/01-cross-account-role -q
---

## Mục tiêu

BYOC bắt đầu bằng một role: khách tạo trong account của họ một role mà account nhà cung cấp được phép assume, kèm
ExternalId để chống "confused deputy". Bài này viết role đó bằng OpenTofu với **hai provider alias** (vendor, customer),
lint trust policy bằng luật công bố, và (khi có LocalStack) apply thật vào hai account giả.

## Đề bài

Trong `starter/role/` (đã có `providers.tf`, `variables.tf`):

1. `trust_policy.json`: trust policy dạng template cho `templatefile`, dùng đúng hai biến `${vendor_account_id}` và
   `${external_id}`. Cho phép **chỉ** `sts:AssumeRole`, Principal là ARN trong account nhà cung cấp (vd.
   `arn:aws:iam::${vendor_account_id}:root` hay một role cụ thể), điều kiện `StringEquals` trên `sts:ExternalId`.
2. `role.tf`: `aws_iam_role.vendor_access` tạo bằng **`provider = aws.customer`**, tên `"${var.prefix}-vendor-access"`,
   `assume_role_policy` từ `templatefile` của tệp trên; output `role_arn`.

Luật lint (`fdecloud.iam_problems(kind="trust")`, chi tiết ở `setup/fde/CLOUD.md`): không `*` trong Action, không
`NotAction`/`NotPrincipal`, Principal không phải `*`, có `sts:ExternalId`.

Với LocalStack, access key 12 chữ số chọn account: provider `vendor` dùng `access_key = var.vendor_account_id`, `customer`
dùng `var.customer_account_id`. Test live dùng `111111111111` và `222222222222`.

## Tiêu chí đạt

`tests/test_cross_account_role.py`:

- `test_trust_policy_lint`: trust policy (thay hai biến bằng giá trị thử, ExternalId ngẫu nhiên) qua lint, Principal trong
  account nhà cung cấp, Action đúng `sts:AssumeRole`, ExternalId lấy từ biến.
- `test_offline_plan_and_secrets`: `fdecloud.static_check` (fmt, validate, `tofu test` với `tests/fixtures/grader.tftest.hcl`
  chạy bằng mock provider, không mạng): role tên đúng, nằm ở account khách, đòi đúng ExternalId, `assume_role_policy` đúng
  bằng `trust_policy.json` sau khi điền biến, Principal trỏ `111111111111`, Action chỉ `sts:AssumeRole`; và
  `secret_problems` của thư mục bằng rỗng.
- `test_live_role_lands_in_customer_account` (cần `localstack-devops`, không có thì SKIP): apply thật, role có trong account
  khách và không có trong account nhà cung cấp. Tên role mang tiền tố của lần chạy; sau test, mọi role mang tiền tố đó
  trong account `222222222222` bị xoá (dọn sẵn của testkit chỉ quét account mặc định).

## Gợi ý

### Gợi ý 1

`templatefile` thay `${...}` trong tệp; JSON trong tệp phải hợp lệ sau khi thay.

### Gợi ý 2

Quên `provider = aws.customer` thì role nằm ở account mặc định. Test mock bắt được vì mock của provider khách trả ARN chứa
`222222222222`.
