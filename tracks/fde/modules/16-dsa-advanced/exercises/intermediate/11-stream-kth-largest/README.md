---
title: "Độ trễ lớn thứ k trên luồng đo"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm running_kth cần viết
  - path: tests/test_stream_kth_largest.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/11-stream-kth-largest -q
complexity: "O(n log k)"
perf:
  - func: running_kth
    n: 600000
    units: 22
    complexity: "O(n log k)"
---

## Mục tiêu

SLA của khách viết theo dạng "request chậm thứ k trong ngày không quá X ms". Agent giám sát nhận từng số đo một và phải
báo giá trị đó **sau mỗi số đo**, không được giữ cả luồng rồi sắp lại. Bài này là min-heap kích thước k cho "phần tử lớn
thứ k trên luồng".

## Đề bài

Viết `running_kth(values, k)` trong `starter/solution.py`:

- `values`: list số nguyên theo thứ tự đến; `k ≥ 1`, không thì raise `ValueError`.
- Trả list cùng độ dài; phần tử `i` là giá trị lớn thứ `k` (đếm cả giá trị trùng) trong `values[0..i]`, hoặc `None` khi
  mới có ít hơn `k` giá trị.

Ví dụ: `running_kth([120, 340, 90, 500, 410], 2)` trả `[None, 120, 120, 340, 410]`.

## Tiêu chí đạt

`tests/test_stream_kth_largest.py`:

- `test_cases`: 7 ca (rỗng, `k = 1`, chưa đủ `k`, ví dụ đề bài, trùng, số âm, `k` bằng độ dài); `test_invalid_k`.
- `test_random_against_brute_force`: 300 luồng ngẫu nhiên (seed cố định) so với sắp lại sau mỗi số đo.
- `test_perf`: `running_kth` ở n = 600.000 số đo với `k = 200.000` xong trong 22 đơn vị máy, cần O(n log k). Test này chặn
  lời giải giữ k giá trị lớn nhất trong list đã sắp bằng `bisect.insort` rồi bỏ phần tử nhỏ nhất bằng `pop(0)` (mỗi
  bước dời O(k) phần tử, tổng O(n·k)), và mọi lời giải sắp lại.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Min-heap giữ đúng k giá trị lớn nhất đã thấy; đỉnh heap là đáp án. Giá trị mới lớn hơn đỉnh thì thay đỉnh
(`heapq.heapreplace`).
