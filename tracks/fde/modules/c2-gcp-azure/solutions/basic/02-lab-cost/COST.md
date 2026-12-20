# Chi phí lab C2 (GCP)

Giả định: region `us-central1`, giá on-demand, một lần chạy trọn lab (intermediate 01 và 02) tối đa 3 giờ, một zone, không
dùng credit dùng thử.

Ngày lấy giá: 2026-12-21
Nguồn: https://cloud.google.com/compute/vm-instance-pricing
Nguồn: https://cloud.google.com/compute/disks-image-pricing
Nguồn: https://cloud.google.com/storage/pricing
Nguồn: https://cloud.google.com/iap/pricing

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| VM `e2-standard-2` (2 vCPU, 8 GB) | 0,067 USD/giờ | 3 giờ | 0,20 USD |
| Persistent disk balanced 30 GB | 0,10 USD/GB-tháng | 3 giờ | 0,01 USD |
| Cloud Storage Standard (bundle ~3 GB) | 0,02 USD/GB-tháng | 3 giờ | 0,01 USD |
| IAP TCP forwarding, Private Google Access, firewall | 0 USD | 3 giờ | 0 USD |
| Cloud Billing budget, Cloud Asset Inventory search | 0 USD | 3 giờ | 0 USD |
| Dự phòng: quên destroy thêm 12 giờ cho VM và disk | 0,072 USD/giờ | 12 giờ | 0,86 USD |
| Tổng | | | 1,08 USD |

Trần của lab: `FDE_CLOUD_BUDGET_USD ≤ 5`.

Không dùng: Cloud NAT (tính theo giờ và theo GB, và mở đường ra internet), external IP (IP tĩnh hay tạm gắn VM đều tính phí
theo giờ), load balancer. VM không có external IP nhận bundle qua Private Google Access tới Cloud Storage, và được quản trị qua
IAP.

## Dọn dẹp

1. `teardown.sh` (intermediate 02): `tofu destroy` trong `site/`.
2. `uv run python -m fdecloud leftovers gcp --run-id <run_id>` phải in "Không còn tài nguyên sót.".
3. Còn sót: xoá tay theo danh sách (`gcloud compute instances delete`, `gcloud compute disks delete`, `gcloud storage rm`).
4. Gỡ budget cuối cùng: `tofu destroy` trong `budget/`.
