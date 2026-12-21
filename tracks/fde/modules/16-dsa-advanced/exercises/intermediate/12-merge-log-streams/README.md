---
title: "Trộn log của hàng nghìn container"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm merge_streams cần viết
  - path: tests/test_merge_log_streams.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/12-merge-log-streams -q
complexity: "O(N log k)"
perf:
  - func: merge_streams
    n: 200000
    units: 12
    complexity: "O(N log k)"
---

## Mục tiêu

Support bundle của khách có log riêng của 2.000 container, mỗi tệp đã sắp theo thời gian. Để đọc một sự cố, bạn cần một
dòng thời gian chung. Module 15 trộn hai dãy bằng hai con trỏ; với k dãy, hai con trỏ thành k con trỏ và việc chọn dãy có
dòng sớm nhất cần một heap.

## Đề bài

Viết `merge_streams(streams)` trong `starter/solution.py`:

- `streams`: list k luồng; mỗi luồng là list cặp `(ts, line)` (`ts` số nguyên, `line` chuỗi) đã sắp theo `ts` không giảm.
  Luồng có thể rỗng.
- Trả list mọi cặp `(ts, line)`, sắp theo `ts` không giảm. Cùng `ts`: luồng có chỉ số nhỏ hơn đứng trước; trong cùng luồng
  giữ thứ tự gốc.

Ví dụ: luồng `[(1, "a1"), (4, "a4")]`, `[(2, "b2")]`, `[(3, "c3"), (9, "c9")]` cho
`[(1, "a1"), (2, "b2"), (3, "c3"), (4, "a4"), (9, "c9")]`.

## Tiêu chí đạt

`tests/test_merge_log_streams.py`:

- `test_cases`: 7 ca (không luồng, luồng rỗng, một luồng, ví dụ đề bài, hoà giữa các luồng, hoà trong một luồng, số âm và
  Unicode).
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với sắp toàn bộ.
- `test_perf`: `merge_streams` ở n = 200.000 dòng trên k = 2.000 luồng xong trong 12 đơn vị máy, cần O(N log k) với N là
  tổng số dòng. Test này chặn lời giải mỗi bước quét đầu của mọi luồng (O(N·k)). Gộp hết rồi `sorted` (O(N log N)) vẫn qua
  ở cỡ này; khác biệt hiện ra khi log không vừa RAM và phải trộn theo luồng.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Heap chứa `(ts, chỉ số luồng, vị trí trong luồng)`. Bộ ba này tự cho đúng luật hoà. `heapq.merge` cũng làm được việc này.
