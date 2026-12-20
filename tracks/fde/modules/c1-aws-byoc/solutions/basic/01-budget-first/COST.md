# Chi phí của bài budget

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| AWS Budgets (budget theo dõi, không gắn action) | 0 USD | 1 tháng | 0 USD |
| Email cảnh báo qua Budgets | 0 USD | 1 tháng | 0 USD |
| Lệnh `tofu apply`/`destroy` (API miễn phí) | 0 USD | 10 phút | 0 USD |
| Tổng | | | 0 USD |

## Dọn dẹp

Budget giữ tới khi xong cả lab, gỡ cuối cùng bằng `tofu destroy` trong `budget/`, rồi
`uv run python -m fdecloud leftovers aws --run-id <run_id>`.
