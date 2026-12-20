---
title: "Số đoạn ngày có tổng chênh lệch đúng bằng k"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm count_runs cần viết
  - path: tests/test_target_sum_runs.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/18-target-sum-runs -q
complexity: "O(n)"
perf:
  - func: count_runs
    n: 300000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Kho của khách ghi chênh lệch tồn kho mỗi ngày (âm là thiếu, dương là thừa). Kiểm toán muốn biết có bao nhiêu **đoạn ngày
liên tiếp** mà tổng chênh lệch đúng bằng một con số nghi vấn `k`. Vì có số âm, cửa sổ trượt hai con trỏ không dùng được.
Bài này là prefix sum kết hợp bảng băm đếm.

## Đề bài

Viết `count_runs(deltas, k)` trong `starter/solution.py`:

- `deltas`: danh sách số nguyên (có thể âm, có thể 0, có thể rỗng); `k`: số nguyên.
- Trả số cặp `(i, j)` với `0 ≤ i ≤ j < len(deltas)` mà `sum(deltas[i..j]) == k` (đoạn khác rỗng, gồm cả hai đầu).
- Không sửa `deltas`.

Ví dụ: `count_runs([1, -1, 1, -1], 0)` trả `4`; `count_runs([3, 4, 7, 2, -3, 1, 4, 2], 7)` trả `4`.

## Tiêu chí đạt

`tests/test_target_sum_runs.py`:

- `test_cases`: 8 ca có biên (rỗng, một phần tử bằng và khác `k`, `k = 0` với nhiều số 0, số âm, `k` âm, không có đoạn
  nào).
- `test_random_against_brute_force`: 300 dãy ngẫu nhiên (seed cố định) so với vét cạn O(n²).
- `test_perf`: `count_runs` ở n = 300.000 ngày xong trong 10 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Tổng đoạn `i..j` là `prefix[j + 1] - prefix[i]`. Với mỗi `j`, bạn cần đếm bao nhiêu `prefix` trước đó bằng một giá trị
cụ thể nào?

### Gợi ý 2

Đừng quên prefix rỗng (tổng 0) trước phần tử đầu tiên.
