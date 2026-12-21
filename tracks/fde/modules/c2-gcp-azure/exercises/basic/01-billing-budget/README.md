---
title: "Budget GCP trước mọi thứ"
level: basic
services: []
files:
  - path: starter/budget/main.tf
    note: Budget và kênh email bạn viết
  - path: starter/budget/variables.tf
    note: Thêm biến billing_account, limit_usd, alert_email
  - path: starter/budget/providers.tf
    note: Provider google với default_labels (đã có)
  - path: starter/budget/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_billing_budget.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c2-gcp-azure/exercises/basic/01-billing-budget -q
---

## Mục tiêu

Cùng việc đầu tiên như C1, trên GCP: budget có cảnh báo trước mọi tài nguyên. Khác AWS ở hai chỗ: budget gắn với **billing
account** (không phải project) và cần quyền `billing.budgets.create` trên billing account đó, còn email cảnh báo đi qua một
notification channel của Cloud Monitoring.

## Đề bài

Trong `starter/budget/`:

- `variables.tf`: thêm `billing_account` (dạng `XXXXXX-XXXXXX-XXXXXX`, validation, **không** default), `limit_usd` (mặc định
  5, validation `0 < x ≤ 5`), `alert_email` (validation, **không** default).
- `main.tf`:
  - `data "google_project" "this"` để lấy số project;
  - `google_monitoring_notification_channel.email` loại `email`, `labels.email_address = var.alert_email`;
  - `google_billing_budget.lab`: trên `var.billing_account`, tên chứa `var.run_id`, `budget_filter.projects =
    ["projects/<số project>"]`, `specified_amount` USD bằng `var.limit_usd`, một `threshold_rules` `CURRENT_SPEND` ≤ 0,8 và một
    `FORECASTED_SPEND` ≤ 1,0, `all_updates_rule` gửi tới kênh email ở trên;
  - output `budget_name`.

## Tiêu chí đạt

`tests/test_billing_budget.py`:

- `test_offline_budget_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock provider) kiểm mọi
  ý ở trên, kể cả hạn mức 6 USD bị từ chối; `secret_problems` rỗng.
- `test_identifiers_not_in_code`: `billing_account`, `alert_email` không có default, không có email hay ID billing account nào
  trong `.tf`.
- `test_live_budget_exists` (cloud thật, mặc định SKIP): cần `FDE_CLOUD_LIVE=1`, `FDE_GCP_PROJECT`,
  `FDE_GCP_CREDENTIALS_FILE`, `FDE_CLOUD_BUDGET_USD ≤ 5`, `FDE_CLOUD_ALERT_EMAIL`, `FDE_GCP_BILLING_ACCOUNT`. Apply, đọc lại
  budget bằng `gcloud billing budgets describe`, destroy, `leftovers gcp` rỗng. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Budget API là API "theo người gọi": provider cần `billing_project` và `user_project_override = true` (đã đặt trong
`providers.tf`) để tính quota vào project lab, không thì lỗi "API has not been used in project ...".

### Gợi ý 2

`budget_filter.projects` nhận **số** project (`projects/123456789012`), không nhận ID chữ (`projects/fde-c2-lab`).
