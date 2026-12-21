# Chi phí của bài TTL

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/spot/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| `g4dn.xlarge` spot, TTL 10 phút (chờ tối đa 25 phút) | 0,30 USD/giờ | 0,5 giờ | 0,15 USD |
| EBS gp3 100 GiB | 0,08 USD/GiB-tháng | 0,5 giờ | 0,01 USD |
| IPv4 public | 0,005 USD/giờ | 0,5 giờ | 0,01 USD |
| Tổng | | | 0,17 USD |

## Dọn dẹp

Máy tự terminate sau 10 phút; test vẫn chạy `tofu destroy` cho role, SG, instance profile, rồi
`uv run python -m fdecloud leftovers aws --run-id <run_id>`.
