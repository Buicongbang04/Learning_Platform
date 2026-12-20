# Chi phí của bài teardown GCP

Giả định: region `us-central1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://cloud.google.com/compute/vm-instance-pricing

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| Site của intermediate 01 (VM, disk, bucket) | 0,072 USD/giờ | 1 giờ | 0,07 USD |
| Cloud Billing budget | 0 USD | 1 giờ | 0 USD |
| Cloud Asset Inventory search của `leftovers gcp` | 0 USD | 1 giờ | 0 USD |
| Tổng | | | 0,07 USD |

## Dọn dẹp

Chính bài này là phần dọn: `teardown.sh` chạy `tofu destroy` cho site, rồi
`uv run python -m fdecloud leftovers gcp --run-id <run_id>`, và chỉ gỡ budget khi sạch.
