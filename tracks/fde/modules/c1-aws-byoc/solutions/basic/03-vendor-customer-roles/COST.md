# Chi phí của bài role vendor và customer

Giả định: region `us-east-1`, giá on-demand công bố (spot ghi riêng).

Ngày lấy giá: 2026-12-21
Nguồn: https://aws.amazon.com/iam/pricing/

| Tài nguyên | Đơn giá | Thời gian | Thành tiền |
| --- | --- | --- | --- |
| IAM role, policy, permissions boundary | 0 USD | 15 phút | 0 USD |
| STS AssumeRole | 0 USD | 15 phút | 0 USD |
| CloudTrail sự kiện quản trị (bản đầu miễn phí) | 0 USD | 15 phút | 0 USD |
| Tổng | | | 0 USD |

## Dọn dẹp

`tofu destroy` trong `roles/`, rồi `uv run python -m fdecloud leftovers aws --run-id <run_id>` cho cả hai account.
