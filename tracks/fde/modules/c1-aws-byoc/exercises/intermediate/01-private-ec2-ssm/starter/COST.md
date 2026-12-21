# Chi phí của bài máy private qua SSM

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/
Nguồn: https://aws.amazon.com/privatelink/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| EC2 `t3.large` | 0,0832 USD/giờ | 2 giờ | 0,17 USD |
| VPC interface endpoint × 8 ENI | 0,08 USD/giờ | 2 giờ | 0,16 USD |
| EBS gp3 30 GiB, S3 | 0,02 USD | 2 giờ | 0,02 USD |
| Tổng | | | 0,35 USD |

Bảng đầy đủ của lab và dòng dự phòng: bài basic 02.

## Dọn dẹp

Test live tự chạy `tofu destroy` khi kết thúc, kể cả khi lỗi; sau đó
`uv run python -m fdecloud leftovers aws --run-id <run_id>` phải rỗng. Chạy tay thì dùng `teardown.sh` của bài
intermediate 02.
