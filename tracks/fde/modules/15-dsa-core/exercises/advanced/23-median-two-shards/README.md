---
title: "Trung vị độ trễ của hai shard đã sắp"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm merged_median cần viết
  - path: tests/test_median_two_shards.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/advanced/23-median-two-shards -q
complexity: "O(log(m + n))"
perf:
  - func: merged_median
    n: 100000000
    units: 8
    complexity: "O(log(m + n))"
---

## Mục tiêu

Hai shard của hệ thống giám sát ở site khách mỗi bên giữ một dãy độ trễ **đã sắp**, rất dài, nằm trên đĩa chậm. Báo cáo
SLA cần trung vị của cả hai dãy gộp lại mà không gộp, không đọc hết. Bài này là câu "median of two sorted arrays": chia
cắt hai dãy sao cho nửa trái gộp lại đúng bằng một nửa, tìm điểm cắt bằng binary search.

## Đề bài

Viết `merged_median(a, b)` trong `starter/solution.py`:

- `a`, `b`: hai dãy **chỉ đọc** có `len(x)` và `x[i]` (`0 ≤ i < len(x)`), mỗi dãy số nguyên **không giảm** (có thể trùng),
  có thể rỗng. Cả hai cùng rỗng thì raise `ValueError`.
- Trả trung vị của `m + n` số gộp lại, kiểu `float`: tổng lẻ thì là phần tử giữa; tổng chẵn thì là trung bình hai phần tử
  giữa.
- Mỗi lần đọc `a[i]` hay `b[j]` được đếm (kể cả đọc gián tiếp qua vòng `for`, `in`, `list(...)`). Chỉ số âm, ngoài phạm vi
  hay slice thì bộ chấm raise lỗi.
- **Trần số lần đọc:** tối đa `4·⌈log₂(m + n + 1)⌉ + 8`.

Ví dụ: `merged_median([1, 3], [2])` trả `2.0`; `merged_median([1, 2], [3, 4])` trả `2.5`; `merged_median([], [5])` trả
`5.0`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_median_two_shards.py`:

- `test_cases`: 9 ca có biên (một bên rỗng, cả hai rỗng là lỗi, một phần tử mỗi bên, tổng chẵn và lẻ, một dãy nằm hẳn
  trước dãy kia, trùng giá trị qua hai dãy, độ dài lệch nhau nhiều, số âm); mỗi ca kiểm kết quả và trần số lần đọc.
- `test_random_against_brute_force`: 300 cặp ngẫu nhiên (seed cố định), độ dài tới 10⁴, so với gộp rồi lấy giữa.
- `test_perf`: `merged_median` ở n = 100.000.000 phần tử mỗi dãy (dãy ảo) xong trong 8 đơn vị máy, cần O(log(m + n)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Viết `kth(k)`: phần tử nhỏ thứ `k` của dãy gộp. Mỗi bước so `a[i + k//2 - 1]` với `b[j + k//2 - 1]` và loại hẳn `k//2`
phần tử nhỏ nhất của một bên.

### Gợi ý 2

Cách khác: binary search điểm cắt `i` trên dãy ngắn hơn, `j = (m + n + 1) // 2 - i`, đúng khi
`a[i-1] ≤ b[j]` và `b[j-1] ≤ a[i]`. Cẩn thận các ô ngoài biên (coi là âm vô cùng và dương vô cùng).
