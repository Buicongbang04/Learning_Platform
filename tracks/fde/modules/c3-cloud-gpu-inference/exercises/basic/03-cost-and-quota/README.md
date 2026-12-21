---
title: "Bảng chi phí lab C3 và kiểm quota GPU"
level: basic
services: []
files:
  - path: starter/COST.md
    note: Bảng chi phí bạn điền
  - path: starter/quota.py
    note: Bốn hàm đọc và so quota (chỉ đọc)
  - path: tests/test_cost_and_quota.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c3-cloud-gpu-inference/exercises/basic/03-cost-and-quota -q
---

## Mục tiêu

Hai thứ chặn lab GPU trước cả khi tốn đồng nào: ngân sách và quota. Tài khoản AWS mới thường có quota vCPU cho máy G bằng 0,
và xin tăng mất 1–3 ngày. Bài này viết bảng chi phí cho cả lab C3 và một script **chỉ đọc** kiểm quota trước khi apply.

## Đề bài

1. `starter/COST.md` theo mẫu `setup/fde/CLOUD.md`: dòng cho `g4dn.xlarge` (ghi rõ `spot`), `EBS`, một dòng **dự phòng** cho
   trường hợp các lớp tự tắt hỏng; `Tổng` ≤ 10 USD; ngày lấy giá, nguồn; mục `## Dọn dẹp` có `tofu destroy` và `leftovers`.
2. `starter/quota.py`:
   - `needed_vcpus(instance_type, count=1)`: số vCPU theo bảng `VCPUS` nhân `count`; loại không có trong bảng hay `count` không
     phải số nguyên ≥ 1 (kể cả `bool`): `ValueError`.
   - `quota_problems(values, instance_type, *, market="spot", count=1)`: `values` là `{"spot": vCPU, "on-demand": vCPU}`;
     trả danh sách lỗi (rỗng khi đủ). Thiếu giá trị của `market` là một lỗi; thiếu quota thì lỗi nêu mã quota (`QUOTAS`) và
     số vCPU cần.
   - `read_quotas(client)`: với client `service-quotas`, đọc quota đã áp (`get_service_quota`) của hai mã; mã chưa từng được
     áp (`NoSuchResourceException`) thì đọc giá trị mặc định (`get_aws_default_service_quota`). Trả `{"spot": ..., "on-demand":
     ...}`.
   - `main()`: dùng `FDE_AWS_VENDOR_PROFILE` (khác `default`) và `FDE_AWS_REGION`, in quota và kết luận, exit 1 khi thiếu.

## Tiêu chí đạt

`tests/test_cost_and_quota.py`:

- `test_cost_table`: `fdecloud.cost_problems(COST.md, cap_usd=10)` rỗng, có các dòng ở trên.
- `test_needed_vcpus`, `test_needed_vcpus_rejects`, `test_quota_problems`.
- `test_read_quotas_with_stub`: `botocore.stub.Stubber`, không gọi mạng; quota on-demand chưa áp thì lấy mặc định.
- `test_live_read_quota` (cloud thật, chỉ đọc, mặc định SKIP): đọc quota thật; thiếu thì SKIP kèm lời nhắc xin quota.
  **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Quota EC2 tính theo **số vCPU** của cả họ máy (G và VT), không theo số máy: `g4dn.xlarge` có 4 vCPU, nên quota 4 là đủ đúng một
máy.

### Gợi ý 2

Không xin được quota kịp thì C3 vẫn học được phần offline; ghi lại trong `COST.md` ngày xin và trạng thái. Đổi sang GPU T4 của
GCP cũng cần quota riêng (`GPUS_ALL_REGIONS`).
