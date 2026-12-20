---
title: "Top k mã lỗi trên toàn bộ site"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm top_codes cần viết
  - path: tests/test_top_error_codes.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/04-top-error-codes -q
complexity: "O(n + u log k)"
perf:
  - func: top_codes
    n: 300000
    units: 10
    complexity: "O(n + u log k)"
---

## Mục tiêu

Mỗi site của khách gửi về bảng đếm mã lỗi trong tuần. Đội sản phẩm chỉ đọc nổi vài nghìn dòng đầu. Bài này là gộp đếm
bằng bảng băm rồi lấy **k phần tử lớn nhất** bằng heap kích thước k, thay vì chọn lần lượt k lần.

## Đề bài

Viết `top_codes(reports, k)` trong `starter/solution.py`:

- `reports`: list cặp `(code, count)`; một `code` (chuỗi) có thể xuất hiện nhiều lần (nhiều site), `count` là số nguyên
  ≥ 0.
- Cộng `count` theo `code`, trả `k` cặp `(code, tổng)` lớn nhất, sắp theo tổng **giảm dần**, hoà thì theo `code`
  **tăng dần** (so chuỗi). Ít hơn `k` mã thì trả hết; `k ≤ 0` thì trả `[]`.

Ví dụ: `top_codes([("E1", 5), ("E2", 9), ("E1", 7)], 1)` trả `[("E1", 12)]`.

## Tiêu chí đạt

`tests/test_top_error_codes.py`:

- `test_cases`: 8 ca (rỗng, một mã, cộng qua nhiều site, `k` lớn hơn số mã, `k = 0`, hoà, đếm 0, Unicode).
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với sắp toàn bộ.
- `test_perf`: `top_codes` ở n = 300.000 dòng (khoảng 200.000 mã, `k = 2.000`) xong trong 10 đơn vị máy, cần
  O(n + u log k) với u là số mã. Test này chặn lời giải chọn phần tử lớn nhất k lần (O(u·k)). Sắp toàn bộ (O(u log u))
  vẫn qua ở cỡ này; phỏng vấn sẽ hỏi bạn khi nào heap thắng sắp.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`heapq.nsmallest(k, items, key=...)` giữ một heap kích thước k. Khoá nào cho "tổng giảm dần, mã tăng dần"?
