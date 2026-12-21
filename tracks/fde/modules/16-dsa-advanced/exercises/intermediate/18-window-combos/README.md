---
title: "Tổ hợp khung giờ bảo trì đạt đúng tổng thời lượng"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm slot_combos cần viết
  - path: tests/test_window_combos.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/18-window-combos -q
complexity: "O(n·S)"
perf:
  - func: slot_combos
    n: 40
    units: 8
    complexity: "O(n·S)"
---

## Mục tiêu

Đợt nâng cấp cần đúng một tổng thời lượng downtime. IT của khách đưa danh sách các khung giờ bảo trì còn trống (mỗi khung
dùng tối đa một lần) và muốn xem **mọi** phương án ghép khung đạt đúng tổng đó để chọn. Bài này là backtracking có cắt nhánh
và khử trùng khi danh sách có giá trị lặp.

## Đề bài

Viết `slot_combos(slots, target)` trong `starter/solution.py`:

- `slots`: list thời lượng khung giờ (phút, số nguyên dương; ≤ 0 thì `ValueError`), có thể trùng giá trị.
- Trả mọi tổ hợp (mỗi phần tử của `slots` dùng tối đa một lần) có tổng **đúng bằng** `target`. Mỗi tổ hợp là tuple giá trị
  sắp tăng; hai tổ hợp cùng các giá trị chỉ tính một lần. Danh sách sắp tăng (so tuple).
- `target = 0` trả `[()]`; `target < 0` trả `[]`.

Ví dụ: `slot_combos([30, 60, 90, 120], 120)` trả `[(30, 90), (120,)]`; `slot_combos([30, 30, 30], 60)` trả `[(30, 30)]`.

## Tiêu chí đạt

`tests/test_window_combos.py`:

- `test_cases`: 7 ca (`target = 0`, `target` âm, không khung, ví dụ đề bài, khung trùng giá trị, khử trùng tổ hợp, không
  có tổ hợp); `test_invalid_slot`.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với thử mọi tập con.
- `test_perf`: `slot_combos` ở n = 40 khung (60–240 phút, cần 480 phút) xong trong 8 đơn vị máy, cần O(n·S) với S là số
  nút được thăm (tập con có tổng chưa vượt `target`). Test này chặn mọi cách thử đủ 2ⁿ tập con; lời giải phải **cắt nhánh**
  ngay khi tổng vượt `target`.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng, đủ cho độ sâu ≤ 40) và giết nó
  khi quá hạn.

## Gợi ý

### Gợi ý 1

Sắp tăng trước. Khi thử phần tử `i` làm phần tử kế tiếp, nếu `slots[i]` lớn hơn phần còn thiếu thì mọi phần tử sau cũng
lớn hơn: dừng vòng lặp, không chỉ bỏ qua.

### Gợi ý 2

Khử trùng không cần `set`: ở cùng một tầng, bỏ qua `slots[i]` khi nó bằng `slots[i - 1]` vừa thử.
