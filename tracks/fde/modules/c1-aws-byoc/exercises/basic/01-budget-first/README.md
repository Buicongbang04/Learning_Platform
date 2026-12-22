---
title: "Budget trước mọi thứ"
level: basic
services: []
files:
  - path: starter/budget/main.tf
    note: Budget bạn viết
  - path: starter/budget/variables.tf
    note: Thêm biến limit_usd và alert_email
  - path: starter/budget/providers.tf
    note: Provider với profile của account customer và default_tags (đã có)
  - path: starter/budget/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_budget_first.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c1-aws-byoc/exercises/basic/01-budget-first -q
---

## Mục tiêu

Việc đầu tiên trên một tài khoản cloud có phí là cái chuông báo khi tiền chạy quá dự kiến, trước cả VPC hay máy. Bài này
dựng budget tháng bằng OpenTofu, kiểm offline bằng mock provider, và chỉ apply thật khi bạn bật đủ ba điều kiện của lab.

## Đề bài

Trong `starter/budget/`:

- `variables.tf`: thêm `limit_usd` (number, mặc định 5, validation `0 < limit_usd ≤ 5`) và `alert_email` (string, **không**
  có default, validation dạng email). Email đặt qua `TF_VAR_alert_email` (test live lấy từ `FDE_CLOUD_ALERT_EMAIL` trong
  `setup/.env`), không bao giờ nằm trong tệp `.tf`.
- `main.tf`: `aws_budgets_budget.lab`, tên chứa `var.run_id`, loại `COST`, `MONTHLY`, đơn vị `USD`, hạn mức
  `var.limit_usd`; một cảnh báo `ACTUAL` theo phần trăm, ngưỡng ≤ 80, và một cảnh báo `FORECASTED` theo phần trăm, ngưỡng
  ≤ 100, cả hai `GREATER_THAN`, gửi tới đúng `var.alert_email`. Output `budget_name`.

Budget nằm ở **account customer**, nơi máy và endpoint của lab tính tiền: `providers.tf` dùng `var.profile` (mặc định
`fde-customer`, test live đặt bằng `FDE_AWS_CUSTOMER_PROFILE`). Khi chạy cloud thật, apply budget **trước** mọi phần khác của lab, và gỡ nó **sau
cùng** (bài intermediate 02). Kiểm bằng `uv run python -m fdecloud budget aws --profile <profile customer> --cap 5`.

Budget chỉ gửi email, số chi tiêu trễ nhiều giờ, và không dừng gì: nó là chuông báo, không phải phanh.

## Tiêu chí đạt

`tests/test_budget_first.py`:

- `test_offline_budget_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock provider, không
  mạng) kiểm mọi ý ở trên, kể cả hạn mức 6 USD và email sai dạng bị từ chối; `secret_problems` rỗng.
- `test_alert_email_not_in_code`: `alert_email` không có default, không có địa chỉ email nào trong `.tf`.
- `test_live_budget_exists` (cloud thật, có phí, mặc định SKIP): cần `FDE_CLOUD_LIVE=1`, `FDE_AWS_VENDOR_PROFILE`,
  `FDE_AWS_CUSTOMER_PROFILE`, `FDE_AWS_REGION`, `FDE_CLOUD_BUDGET_USD ≤ 5` và `FDE_CLOUD_ALERT_EMAIL`; budget dựng ở account
  customer. Apply, đọc lại budget bằng API, destroy, rồi
  `fdecloud.leftovers` rỗng. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Mỗi khối `notification` là một cảnh báo. `threshold_type = "PERCENTAGE"` tính theo hạn mức, nên 80 nghĩa là 4 USD với hạn
mức 5 USD.

### Gợi ý 2

AWS chỉ gửi cảnh báo `FORECASTED` khi đã có vài ngày dữ liệu chi tiêu; với lab chạy vài giờ, cảnh báo `ACTUAL` là cái
thật sự kêu. Giữ cả hai: tài khoản lab có thể còn thứ khác đang chạy.
