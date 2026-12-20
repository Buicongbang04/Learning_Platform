# Chi phí của bài teardown

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| Site của intermediate 01 (máy, endpoint, ổ, bucket) | 0,175 USD/giờ | 1 giờ | 0,18 USD |
| AWS Budgets | 0 USD | 1 giờ | 0 USD |
| Gọi API của `leftovers` (EC2 Describe, Tagging API) | 0 USD | 1 giờ | 0 USD |
| Tổng | | | 0,18 USD |

## Dọn dẹp

Chính bài này là phần dọn: `teardown.sh` chạy `tofu destroy` cho site, rồi
`uv run python -m fdecloud leftovers aws --run-id <run_id>`, và chỉ gỡ budget khi sạch.
