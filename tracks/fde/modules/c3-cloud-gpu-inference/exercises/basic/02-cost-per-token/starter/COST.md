# Giá tham chiếu cho bài chi phí mỗi token

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Bài này chạy offline, không tạo tài nguyên. Bảng dưới là giá dùng làm đầu vào ví dụ (một giờ benchmark ở intermediate 01).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/
Nguồn: https://aws.amazon.com/ec2/spot/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| `g4dn.xlarge` on-demand (tham chiếu, không dùng) | 0,526 USD/giờ | 0 giờ | 0 USD |
| `g4dn.xlarge` spot (trần `max_price`) | 0,30 USD/giờ | 1 giờ | 0,30 USD |
| EBS gp3 100 GiB | 0,08 USD/GiB-tháng | 1 giờ | 0,01 USD |
| Tổng | | | 0,31 USD |

## Dọn dẹp

Không có tài nguyên. Phần chạy thật dọn bằng `tofu destroy` và `uv run python -m fdecloud leftovers aws --run-id <run_id>`
(intermediate 01, 02).
