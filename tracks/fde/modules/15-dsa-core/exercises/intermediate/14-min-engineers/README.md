---
title: "Số kỹ sư tối thiểu cho lịch onsite"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm min_engineers cần viết
  - path: tests/test_min_engineers.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/14-min-engineers -q
complexity: "O(n log n)"
perf:
  - func: min_engineers
    n: 100000
    units: 15
    complexity: "O(n log n)"
---

## Mục tiêu

Quý tới đội FDE có hàng trăm lịch onsite ở nhiều khách, nhiều lịch chồng nhau. Quản lý hỏi: cần ít nhất bao nhiêu kỹ sư
để không lịch nào bị bỏ? Bài này là "meeting rooms": số kỹ sư tối thiểu bằng số lịch chồng nhau nhiều nhất tại một thời
điểm, tính bằng quét sự kiện sau khi sắp, hoặc bằng heap thời điểm kết thúc.

## Đề bài

Viết `min_engineers(visits)` trong `starter/solution.py`:

- `visits`: danh sách cặp số nguyên `(start, end)` (giờ tính từ một mốc), nửa mở `[start, end)`, không theo thứ tự.
  `start ≥ end` là dữ liệu sai: raise `ValueError`.
- Một kỹ sư làm được hai lịch khi chúng không chồng nhau; lịch kết thúc lúc `t` và lịch bắt đầu lúc `t` **không** chồng
  nhau (kỹ sư đi thẳng từ khách này sang khách kia).
- Trả số kỹ sư tối thiểu; không có lịch nào thì `0`. Không sửa `visits`.

Ví dụ: `min_engineers([(9, 12), (10, 11), (12, 15), (11, 13)])` trả `2`.

## Tiêu chí đạt

`tests/test_min_engineers.py`:

- `test_cases`: 8 ca có biên (rỗng, một lịch, nối đuôi nhau, trùng hệt, lồng nhau, tất cả chồng nhau, số âm).
- `test_invalid_visit`: `start = end` và `start > end` đều `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với đếm từng giờ.
- `test_perf`: `min_engineers` ở n = 100.000 lịch xong trong 15 đơn vị máy, cần O(n log n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Tách thành hai danh sách đã sắp: các thời điểm bắt đầu và các thời điểm kết thúc. Quét như trộn hai dãy.

### Gợi ý 2

Khi một lịch bắt đầu đúng lúc lịch khác kết thúc, xử lý sự kiện nào trước để kỹ sư được dùng lại?
