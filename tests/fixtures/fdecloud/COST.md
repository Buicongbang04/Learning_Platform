# Chi phí lab C1

Ngày lấy giá: 2026-12-18. Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/ và https://aws.amazon.com/vpc/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| EC2 t3.micro | 0,0104 USD/giờ | 2 giờ | 0,02 USD |
| NAT Gateway | 0,045 USD/giờ | 2 giờ | 0,09 USD |
| VPC endpoint Interface | 0,01 USD/giờ | 2 giờ | 0,02 USD |
| **Tổng** | | | **0,13 USD** |

## Dọn dẹp

Chạy `tofu destroy`, rồi `uv run python -m fdecloud leftovers aws --run-id <run_id>` phải in rỗng.
