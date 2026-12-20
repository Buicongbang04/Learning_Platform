---
title: "Bộ ba bút toán triệt tiêu nhau"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm zero_triples cần viết
  - path: tests/test_zero_sum_triples.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/15-zero-sum-triples -q
complexity: "O(n²)"
perf:
  - func: zero_triples
    n: 1500
    units: 10
    complexity: "O(n²)"
---

## Mục tiêu

Hệ thống đối soát của khách nghi có người tách một giao dịch thành ba bút toán điều chỉnh triệt tiêu nhau để lách ngưỡng
duyệt. Bạn cần liệt kê mọi bộ ba giá trị có tổng bằng 0. Bài này là "3Sum": sắp rồi dùng hai con trỏ cho mỗi phần tử
đầu, O(n²) thay vì O(n³), và khử trùng **theo giá trị** cho đúng.

## Đề bài

Viết `zero_triples(values)` trong `starter/solution.py`:

- `values`: danh sách số nguyên (có thể âm, có thể trùng, có thể rỗng).
- Trả danh sách các bộ `(a, b, c)` với `a ≤ b ≤ c` và `a + b + c == 0`, trong đó `a`, `b`, `c` lấy từ **ba vị trí khác
  nhau** của `values` (vd. `(0, 0, 0)` chỉ hợp lệ khi có ít nhất ba số 0).
- Mỗi bộ giá trị xuất hiện **một lần**; danh sách sắp tăng (so tuple). Không sửa `values`.

Ví dụ: `zero_triples([-1, 0, 1, 2, -1, -4])` trả `[(-1, -1, 2), (-1, 0, 1)]`.

## Tiêu chí đạt

`tests/test_zero_sum_triples.py`:

- `test_cases`: 8 ca có biên (rỗng, ít hơn ba phần tử, hai số 0 và ba số 0, toàn dương, trùng nhiều, không có bộ nào).
- `test_random_against_brute_force`: 200 bộ ngẫu nhiên (seed cố định) so với vét cạn O(n³).
- `test_perf`: `zero_triples` ở n = 1500 xong trong 10 đơn vị máy, cần O(n²).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Sau khi sắp, cố định `a = v[i]` thì bài còn lại là "tìm hai số có tổng `-a`" trên đoạn đã sắp bên phải `i`.

### Gợi ý 2

Bỏ qua `i` khi `v[i] == v[i - 1]`; sau khi tìm được một cặp, nhảy qua các giá trị trùng ở cả hai đầu.
