---
title: "Ước lượng back-of-envelope: QPS, lưu trữ, băng thông"
level: basic
services: []
files:
  - path: starter/estimate.py
    note: Hàm estimate cần viết
  - path: tests/test_capacity_estimate.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/basic/01-capacity-estimate -q
---

## Mục tiêu

Năm phút đầu của mọi buổi system design là ước lượng: bao nhiêu request mỗi giây lúc cao điểm, bao nhiêu TB sau một năm,
bao nhiêu Gbit/s ra ngoài. Con số sai một bậc thì thiết kế sai cả bậc. Bài này viết công cụ ước lượng với công thức **viết
rõ từng bước**, vì bài intermediate 03 tính lại con số trong design doc của bạn bằng đúng công thức này.

## Đề bài

Viết `estimate(inputs)` trong `starter/estimate.py` (Python 3.12, chỉ thư viện chuẩn).

**Đầu vào** là mapping (bất kỳ `collections.abc.Mapping`, không chỉ `dict`) có **đúng** 8 khoá:

| Khoá | Kiểu | Ý nghĩa |
| --- | --- | --- |
| `daily_users` | số ≥ 0 | Người dùng hoạt động mỗi ngày (DAU) |
| `writes_per_user` | số ≥ 0 | Số lần ghi mỗi người mỗi ngày |
| `reads_per_user` | số ≥ 0 | Số lần đọc mỗi người mỗi ngày |
| `peak_factor` | số ≥ 1 | Cao điểm gấp bao nhiêu lần trung bình |
| `bytes_per_write` | số ≥ 0 | Byte lưu cho mỗi lần ghi |
| `bytes_per_read` | số ≥ 0 | Byte trả về cho mỗi lần đọc |
| `retention_days` | nguyên ≥ 1 | Số ngày giữ dữ liệu |
| `replication` | nguyên ≥ 1 | Số bản sao lưu trữ |

"Số" là `int` hoặc `float` hữu hạn, không phải `bool`. Sai (không phải mapping, thiếu khoá, khoá lạ, sai kiểu, âm, `nan`,
`peak_factor < 1`, `retention_days`/`replication` không phải `int` hay < 1) thì raise `InputError` (đã có sẵn, lớp con
của `ValueError`), thông báo nêu tên khoá.

**Công thức** (một ngày = 86.400 giây, không làm tròn):

1. `write_qps = daily_users × writes_per_user / 86400`
2. `read_qps = daily_users × reads_per_user / 86400`
3. `peak_qps = (write_qps + read_qps) × peak_factor`
4. `storage_bytes = daily_users × writes_per_user × bytes_per_write × retention_days × replication`
5. `peak_egress_bps = read_qps × peak_factor × bytes_per_read × 8` (bit/giây ra ngoài lúc cao điểm)

Trả mapping đúng 5 khoá trên. Không sửa mapping đầu vào.

Ví dụ: 1 triệu DAU, 10 ghi và 50 đọc mỗi người, cao điểm ×3, 1.000 byte mỗi lần ghi, 4.000 byte mỗi lần đọc, giữ 365 ngày,
3 bản sao: khoảng 116 ghi/s, 579 đọc/s, 2.083 request/s cao điểm, 1,095·10¹³ byte (≈ 11 TB), 55,6 Mbit/s.

## Tiêu chí đạt

`tests/test_capacity_estimate.py`:

- `test_worked_example`: đúng ví dụ trên.
- `test_formula`: 6 ca biên (không user, chỉ đọc, chỉ ghi, không có đỉnh, một ngày một bản sao, số thực lớn).
- `test_scaling_properties`: 20 bộ ngẫu nhiên (seed cố định) khớp công thức; gấp đôi user thì mọi con số gấp đôi.
- `test_invalid_input`: 10 dạng đầu vào sai đều `InputError`, thông báo nêu khoá.
- `test_accepts_any_mapping` (`MappingProxyType`), `test_does_not_mutate_inputs`.

## Gợi ý

### Gợi ý 1

Kiểm `bool` trước khi kiểm số: `isinstance(True, int)` là `True`.

### Gợi ý 2

Khi ước lượng bằng tay, làm tròn 86.400 thành 10⁵ là đủ (sai 16%); trong code thì dùng đúng 86.400 vì bộ chấm so sai số
rất nhỏ.
