# Chi phí của bài benchmark GPU

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/spot/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| `g4dn.xlarge` spot (trần `max_price` 0,30) | 0,30 USD/giờ | 1 giờ | 0,30 USD |
| EBS gp3 100 GiB | 0,08 USD/GiB-tháng | 1 giờ | 0,01 USD |
| IPv4 public | 0,005 USD/giờ | 1 giờ | 0,01 USD |
| S3 chứa model ~1 GB | 0,023 USD/GB-tháng | 1 giờ | 0,01 USD |
| Tổng | | | 0,33 USD |

## Dọn dẹp

Test live chạy `tofu destroy` khi kết thúc (bucket model có `force_destroy`); máy còn tự tắt sau 60 phút. Kiểm:
`uv run python -m fdecloud leftovers aws --run-id <run_id>`.
