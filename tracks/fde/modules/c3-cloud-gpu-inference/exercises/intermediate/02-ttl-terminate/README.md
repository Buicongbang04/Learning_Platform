---
title: "TTL 10 phút: máy GPU tự terminate, và kiểm toán máy GPU còn chạy"
level: intermediate
services: []
files:
  - path: starter/audit.py
    note: Hàm kiểm toán bạn viết
  - path: starter/gpu
    note: Máy GPU ba lớp tự tắt (lời giải basic 01, đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/test_ttl_terminate.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c3-cloud-gpu-inference/exercises/intermediate/02-ttl-terminate -q
---

## Mục tiêu

Ba lớp tự tắt ở basic 01 mới là cấu hình. Bài này chứng minh lớp thời gian chạy thật (máy TTL 10 phút tự `terminated`) và viết
một kiểm toán đọc danh sách máy của tài khoản, chỉ ra máy GPU nào đang chạy mà thiếu một lớp. Kiểm toán đó chạy được hằng ngày
trên account của khách, không chỉ trong lab.

## Đề bài

Viết `autostop_problems(instances, behaviors, *, now)` trong `starter/audit.py`:

- `instances`: danh sách `Instances` của `ec2.describe_instances` (dict có `InstanceId`, `InstanceType`, `State.Name`,
  `LaunchTime` có múi giờ, `Tags`, và `InstanceLifecycle = "spot"` với máy spot).
- `behaviors`: `{instance_id: "terminate" | "stop"}` từ `describe_instance_attribute(Attribute="instanceInitiatedShutdownBehavior")`.
- `now`: thời điểm có múi giờ; thiếu múi giờ thì `ValueError`.
- Chỉ xét máy GPU (họ bắt đầu bằng `g` hay `p` rồi chữ số, ví dụ `g4dn`, `g6`, `p3`) ở trạng thái `pending` hay `running`.
- Mỗi máy, mỗi lớp thiếu là **một dòng** bắt đầu bằng ID máy: không phải spot; hành vi tắt không phải `terminate` (thiếu trong
  `behaviors` cũng là lỗi); thiếu tag `fde-expires`, tag sai dạng `YYYY-MM-DD` hay ngày đã qua; đã chạy quá `MAX_MINUTES`
  (120) phút.

## Tiêu chí đạt

`tests/test_ttl_terminate.py`:

- `test_clean_gpu_passes`, `test_each_layer_reported` (5 ca), `test_stop_behavior_reported`, `test_only_live_gpu_instances`,
  `test_naive_now_rejected`: chạy offline trên dữ liệu dựng sẵn.
- `test_live_ttl_terminates_itself` (cloud thật, có phí, mặc định SKIP): apply `gpu/` với `ttl_minutes = 10`, kiểm toán máy
  mới phải sạch, chờ tối đa 25 phút tới khi máy tự `terminated`, destroy phần còn lại, `leftovers` rỗng. **Chạy bằng terminal.
  Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

`describe_instances` không trả hành vi tắt; phải gọi `describe_instance_attribute` cho từng máy. Đó là lý do hàm nhận
`behaviors` riêng.

### Gợi ý 2

Máy `stopped` không tính tiền giờ máy nhưng ổ vẫn tính; kiểm toán này chỉ nhìn máy đang chạy, còn ổ sót là việc của
`fdecloud leftovers`.
