# Chi phí của bài budget GCP

Giả định: region `us-central1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://cloud.google.com/billing/docs/how-to/budgets

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| Cloud Billing budget | 0 USD | 1 tháng | 0 USD |
| Notification channel email (Cloud Monitoring) | 0 USD | 1 tháng | 0 USD |
| Lệnh `tofu apply`/`destroy` (API miễn phí) | 0 USD | 10 phút | 0 USD |
| Tổng | | | 0 USD |

## Dọn dẹp

Budget giữ tới khi xong cả lab, gỡ cuối cùng bằng `tofu destroy` trong `budget/`, rồi
`uv run python -m fdecloud leftovers gcp --run-id <run_id>`.
