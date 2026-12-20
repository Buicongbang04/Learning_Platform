---
title: "Trung bình trượt của độ trễ"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm moving_average cần viết
  - path: tests/test_latency_moving_average.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/10-latency-moving-average -q
complexity: "O(n)"
perf:
  - func: moving_average
    n: 500000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Dashboard của khách vẽ độ trễ từng request và nhảy loạn; đội vận hành muốn đường trung bình trượt để thấy xu hướng. Máy
giám sát của khách yếu, chuỗi dài, cửa sổ rộng. Bài này là sliding window cố định: cộng phần tử mới, trừ phần tử rơi khỏi
cửa sổ, thay vì cộng lại cả cửa sổ mỗi bước.

## Đề bài

Viết `moving_average(latencies, k)` trong `starter/solution.py`:

- `latencies`: danh sách số (ms, `int` hoặc `float`), `k`: số nguyên, độ rộng cửa sổ.
- Trả danh sách `len(latencies) - k + 1` số thực; phần tử thứ `i` là trung bình của `latencies[i : i + k]`.
- `k > len(latencies)` thì trả `[]`. `k ≤ 0` thì raise `ValueError`.
- Bộ chấm so với sai số tương đối `1e-9` (tuyệt đối `1e-6` gần 0), nên cộng dồn số thực là chấp nhận được.

Ví dụ: `moving_average([10, 20, 30, 40], 2)` trả `[15.0, 25.0, 35.0]`.

## Tiêu chí đạt

`tests/test_latency_moving_average.py`:

- `test_cases`: 7 ca có biên (rỗng, `k = 1`, `k` bằng độ dài, `k` lớn hơn độ dài, số thực, giá trị 0).
- `test_invalid_window`: `k = 0` và `k = -3` đều `ValueError`.
- `test_random_against_brute_force`: 300 chuỗi ngẫu nhiên (seed cố định) so với tính trực tiếp từng cửa sổ.
- `test_perf`: `moving_average` ở n = 500.000 điểm với `k = 5.000` xong trong 10 đơn vị máy, cần O(n), không phụ thuộc
  `k`.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Tổng của cửa sổ `i + 1` bằng tổng cửa sổ `i` cộng phần tử nào và trừ phần tử nào?
