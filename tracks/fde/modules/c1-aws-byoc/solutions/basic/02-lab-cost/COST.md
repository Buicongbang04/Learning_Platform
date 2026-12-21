# Chi phí lab C1

Giả định: region `us-east-1`, giá on-demand, một lần chạy trọn lab (intermediate 01 và 02) tối đa 3 giờ, hai Availability
Zone, không có Free Tier (tài khoản lab không mới). Lab không tạo khoá KMS riêng: ổ và bucket mã hoá bằng khoá do AWS quản lý
(miễn phí); endpoint `kms` chỉ để máy gọi KMS nếu khách bắt dùng khoá của họ.

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/
Nguồn: https://aws.amazon.com/privatelink/pricing/
Nguồn: https://aws.amazon.com/ebs/pricing/
Nguồn: https://aws.amazon.com/s3/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| EC2 `t3.large` (2 vCPU, 8 GiB), account customer | 0,0832 USD/giờ | 3 giờ | 0,25 USD |
| VPC interface endpoint (ssm, ssmmessages, ec2messages, kms) × 2 AZ = 8 ENI | 0,01 USD/giờ/ENI | 3 giờ | 0,24 USD |
| Dữ liệu qua interface endpoint (lệnh và log SSM; bundle đi qua S3 gateway, miễn phí) | 0,01 USD/GB | 1 GB | 0,01 USD |
| EBS gp3 30 GiB (ổ root) | 0,08 USD/GiB-tháng | 3 giờ | 0,01 USD |
| S3 Standard (bundle ~3 GB, xoá cùng lab) | 0,023 USD/GB-tháng | 3 giờ | 0,01 USD |
| S3 gateway endpoint, SSM Run Command, Session Manager | 0 USD | 3 giờ | 0 USD |
| AWS Budgets (không gắn action) | 0 USD | 1 tháng | 0 USD |
| Dự phòng: quên destroy thêm 12 giờ cho EC2 và endpoint | 0,1632 USD/giờ | 12 giờ | 1,96 USD |
| Tổng | | | 2,48 USD |

Trần của lab: `FDE_CLOUD_BUDGET_USD ≤ 5`. Budget tháng (basic 01) đặt 5 USD; cảnh báo `ACTUAL` 80% kêu ở 4 USD, trước
trần.

Không dùng: NAT gateway (0,045 USD/giờ cộng phí dữ liệu, và mở đường ra internet), Elastic IP (tính phí từ 2024 cả khi gắn
máy), load balancer. Máy không có đường ra internet, nên mọi gói đi qua S3 gateway endpoint (miễn phí).

## Dọn dẹp

1. `tofu destroy` trong `site/` (intermediate 01) bằng `teardown.sh` (intermediate 02).
2. `uv run python -m fdecloud leftovers aws --run-id <run_id>` phải in "Không còn tài nguyên sót." cho cả account vendor
   và customer.
3. Còn sót: `uv run python -m fdecloud sweep aws --run-id <run_id>` (xem), rồi thêm `--yes` (xoá).
4. Gỡ budget cuối cùng: `tofu destroy` trong `budget/`.
