# Chi phí của bài VM private qua IAP

Giả định: region `us-central1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://cloud.google.com/compute/vm-instance-pricing

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| VM `e2-standard-2` | 0,067 USD/giờ | 2 giờ | 0,13 USD |
| Persistent disk balanced 30 GB | 0,10 USD/GB-tháng | 2 giờ | 0,01 USD |
| Cloud Storage, IAP, Private Google Access | 0,01 USD | 2 giờ | 0,01 USD |
| Tổng | | | 0,15 USD |

Bảng đầy đủ của lab và dòng dự phòng: bài basic 02.

## Dọn dẹp

Test live tự chạy `tofu destroy` khi kết thúc, kể cả khi lỗi; sau đó
`uv run python -m fdecloud leftovers gcp --run-id <run_id>` phải rỗng.
