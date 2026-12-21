# Chi phí lab C3

Giả định: region `us-east-1`, một lần chạy intermediate 01 (benchmark) và 02 (TTL), máy spot, tổng thời gian máy chạy tối đa
2 giờ nhờ TTL.

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/ec2/spot/pricing/
Nguồn: https://aws.amazon.com/ec2/pricing/on-demand/
Nguồn: https://aws.amazon.com/ebs/pricing/
Nguồn: https://aws.amazon.com/vpc/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| `g4dn.xlarge` spot, trả tối đa `max_price` | 0,30 USD/giờ | 2 giờ | 0,60 USD |
| EBS gp3 100 GiB (ổ root của máy GPU) | 0,08 USD/GiB-tháng | 2 giờ | 0,02 USD |
| IPv4 public | 0,005 USD/giờ | 2 giờ | 0,01 USD |
| S3 Standard chứa model (~1 GB) và báo cáo | 0,023 USD/GB-tháng | 1 ngày | 0,01 USD |
| Dự phòng: TTL hỏng, máy chạy thêm 12 giờ ở giá on-demand | 0,526 USD/giờ | 12 giờ | 6,31 USD |
| Tổng | | | 6,95 USD |

Trần của lab: `FDE_CLOUD_BUDGET_USD ≤ 10`. Dòng dự phòng tính theo giá on-demand vì là trường hợp xấu nhất khi các lớp tự
tắt hỏng và ai đó đổi sang on-demand.

Region khác: ở `ap-southeast-1`, `g4dn.xlarge` on-demand khoảng 0,74 USD/giờ (bảng giá công bố, kiểm lại), dòng dự phòng 12 giờ
thành khoảng 8,8 USD và tổng khoảng 9,5 USD, sát trần 10 USD. Chạy ở đó thì rút dự phòng (TTL ngắn hơn) hoặc nâng trần có
chủ đích.

## Dọn dẹp

1. `tofu destroy` trong `gpu/` (test live tự chạy khi kết thúc).
2. `uv run python -m fdecloud leftovers aws --run-id <run_id>`: phải không còn instance, spot request, volume.
3. Còn sót: `uv run python -m fdecloud sweep aws --run-id <run_id> --yes` (huỷ spot request trước khi terminate máy).
4. `uv run python quota.py` không tạo gì, không cần dọn.
