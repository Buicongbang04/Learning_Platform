---
title: "Tổng dung lượng theo khoảng ngày"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm range_totals cần viết
  - path: tests/test_usage_range.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/07-usage-range -q
complexity: "O(n + q)"
perf:
  - func: range_totals
    n: 200000
    units: 10
    complexity: "O(n + q)"
---

## Mục tiêu

Hợp đồng của khách tính phí theo dung lượng lưu trữ tăng thêm mỗi ngày. Phòng tài chính của họ hỏi liên tục: "từ ngày
12 tới ngày 40 tăng bao nhiêu?", "quý trước?", hàng nghìn câu một lần đối soát. Bài này là prefix sum: trả mỗi câu O(1)
sau một lượt chuẩn bị O(n).

## Đề bài

Viết `range_totals(daily, queries)` trong `starter/solution.py`:

- `daily`: danh sách số nguyên, `daily[d]` là dung lượng tăng thêm (GB) của ngày `d`; có thể âm (ngày khách xoá dữ liệu,
  hay bút toán điều chỉnh).
- `queries`: danh sách cặp `(lo, hi)`, **gồm cả hai đầu**, chỉ số ngày bắt đầu từ 0.
- Trả danh sách cùng độ dài `queries`, phần tử thứ `k` là `sum(daily[lo..hi])` của câu thứ `k`.
- Câu sai (`lo < 0`, `hi ≥ len(daily)` hay `lo > hi`) thì raise `ValueError`. `queries` rỗng thì trả `[]`.
- Không sửa đầu vào.

Ví dụ: `range_totals([5, -2, 7, 1], [(0, 3), (1, 2), (3, 3)])` trả `[11, 5, 1]`.

## Tiêu chí đạt

`tests/test_usage_range.py`:

- `test_cases`: 7 ca có biên (không có câu hỏi, một ngày, cả dãy, `lo = hi`, số âm, câu hỏi lặp lại).
- `test_invalid_query`: 4 dạng câu sai đều `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với cộng trực tiếp.
- `test_perf`: `range_totals` ở n = 200.000 ngày và 200.000 câu hỏi xong trong 10 đơn vị máy, cần O(n + q).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Nếu `prefix[k]` là tổng `k` ngày đầu, thì tổng từ `lo` tới `hi` là hiệu của hai giá trị nào?

### Gợi ý 2

Cho `prefix` dài `n + 1` với `prefix[0] = 0` để khỏi xử lý riêng `lo = 0`.
