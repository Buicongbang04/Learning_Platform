---
title: "Tìm offset trong ring buffer đã xoay"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm find_in_ring cần viết
  - path: tests/test_rotated_ring_search.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/16-rotated-ring-search -q
complexity: "O(log n)"
perf:
  - func: find_in_ring
    n: 100000000
    units: 8
    complexity: "O(log n)"
---

## Mục tiêu

Thiết bị ghi log ở site khách lưu chỉ mục offset trong một ring buffer: các offset tăng dần, nhưng điểm bắt đầu của vòng
đã trôi tới đâu đó giữa mảng. Mỗi lần đọc một ô là một lần đọc qua cổng serial chậm. Bài này là binary search trên mảng
đã sắp bị xoay: vẫn O(log n) dù không biết điểm xoay.

## Đề bài

Viết `find_in_ring(ring, target)` trong `starter/solution.py`:

- `ring`: dãy **chỉ đọc** có `len(ring)` và `ring[i]` (`0 ≤ i < len(ring)`). Các giá trị là số nguyên **khác nhau**, là
  một dãy tăng dần bị xoay vòng `k` bước (`0 ≤ k < n`): vd. `[40, 50, 10, 20, 30]`. Có thể rỗng.
- Trả chỉ số `i` với `ring[i] == target`, không có thì `-1`.
- Mỗi lần đọc `ring[i]` được đếm (kể cả đọc gián tiếp qua `in`, `index`, vòng `for`). Chỉ số âm, ngoài phạm vi hay slice
  thì bộ chấm raise lỗi.
- **Trần số lần đọc:** tối đa `3·⌈log₂(n + 1)⌉ + 3`, với `n = len(ring)`.

Ví dụ: `find_in_ring([40, 50, 10, 20, 30], 20)` trả `3`; với `target = 35` trả `-1`.

## Tiêu chí đạt

`tests/test_rotated_ring_search.py`:

- `test_cases`: 11 ca có biên (rỗng, một phần tử có và không có, không xoay, xoay một bước, xoay `n - 1` bước, đích ở
  điểm xoay, đích nhỏ hơn mọi giá trị, lớn hơn mọi giá trị, nằm giữa hai giá trị, số âm); mỗi ca kiểm kết quả và trần.
- `test_random_against_brute_force`: 300 vòng ngẫu nhiên (seed cố định), `n` tới 10⁶, kiểm kết quả và trần số lần đọc.
- `test_perf`: `find_in_ring` ở n = 100.000.000 phần tử (dãy ảo, không nằm trong RAM) xong trong 8 đơn vị máy, cần
  O(log n). Đọc tuần tự không qua.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Ở mỗi bước, trong hai nửa `[lo, mid]` và `[mid, hi]`, ít nhất một nửa đã sắp tăng. So `ring[lo]` với `ring[mid]` để biết
nửa nào.

### Gợi ý 2

Hoặc làm hai lượt: tìm điểm xoay (phần tử nhỏ nhất) bằng cách so với `ring[n - 1]`, rồi binary search trên đúng một đoạn.
