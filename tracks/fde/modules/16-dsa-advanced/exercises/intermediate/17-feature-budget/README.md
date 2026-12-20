---
title: "Chọn tính năng trong ngân sách ngày công"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm pick_features cần viết
  - path: tests/test_feature_budget.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/17-feature-budget -q
complexity: "O(n·B)"
perf:
  - func: pick_features
    n: 200
    units: 20
    complexity: "O(n·B)"
---

## Mục tiêu

Khách có danh sách tính năng muốn làm trong quý, mỗi cái có ước lượng ngày công và điểm giá trị do sponsor chấm. Ngân sách
ngày công cố định. Bạn cần tập tính năng tổng giá trị lớn nhất, và giải thích được vì sao "làm cái có tỉ lệ giá trị/ngày
cao nhất trước" không phải lúc nào cũng tối ưu. Bài này là 0/1 knapsack bằng quy hoạch động, có dựng lại lựa chọn.

## Đề bài

Viết `pick_features(features, budget)` trong `starter/solution.py`:

- `features`: list bộ ba `(name, days, value)`; `name` duy nhất (trùng thì `ValueError`), `days` nguyên dương (≤ 0 thì
  `ValueError`), `value` nguyên ≥ 0. `budget` nguyên ≥ 0 (âm thì `ValueError`).
- Mỗi tính năng làm trọn hoặc không làm.
- Trả cặp `(tổng giá trị lớn nhất, list tên đã chọn)`; list tên theo **thứ tự trong `features`**, tổng `days` ≤ `budget`,
  tổng `value` bằng giá trị lớn nhất. Nhiều tập cùng tối ưu thì tập nào cũng được.

Ví dụ: `sso` (5 ngày, 40), `audit-log` (3, 25), `export-pdf` (4, 30), `dark-mode` (2, 5), ngân sách 7: trả
`(55, ["audit-log", "export-pdf"])`.

## Tiêu chí đạt

`tests/test_feature_budget.py` kiểm tập trả về hợp lệ và tối ưu (không so với một tập cố định):

- `test_cases`: 7 ca (không tính năng, ngân sách 0, ví dụ đề bài, đủ làm hết, tham lam theo tỉ lệ sai, giá trị 0, Unicode
  vừa khít); `test_invalid_input`: ngày công 0, ngân sách âm, tên trùng.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với giá trị tối ưu tính độc lập.
- `test_perf`: `pick_features` ở n = 200 tính năng, ngân sách B = 10.000 ngày xong trong 20 đơn vị máy, cần O(n·B). Test
  này chặn mọi cách thử các tập con (2ⁿ).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`best[i][b]` = giá trị lớn nhất dùng `i` tính năng đầu với ngân sách `b`. Giữ cả bảng (hoặc một bảng đánh dấu "có chọn")
để đi ngược từ `(n, B)` ra tập đã chọn.
