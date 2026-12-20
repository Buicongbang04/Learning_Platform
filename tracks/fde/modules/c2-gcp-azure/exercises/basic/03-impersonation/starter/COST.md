# Chi phí của bài impersonate

Giả định: region `us-central1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://cloud.google.com/iam/pricing

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| Service account, IAM binding | 0 USD | 15 phút | 0 USD |
| Token ngắn hạn (IAM Credentials API) | 0 USD | 15 phút | 0 USD |
| Cloud Audit Logs (Admin Activity) | 0 USD | 15 phút | 0 USD |
| Tổng | | | 0 USD |

## Dọn dẹp

`tofu destroy` trong `access/`, rồi `uv run python -m fdecloud leftovers gcp --run-id <run_id>`.
