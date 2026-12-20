---
title: "Trộn log của hai node theo thời gian"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm merge_logs cần viết
  - path: tests/test_merge_logs.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/06-merge-logs -q
complexity: "O(n + m)"
perf:
  - func: merge_logs
    n: 200000
    units: 10
    complexity: "O(n + m)"
---

## Mục tiêu

Sự cố xảy ra giữa node `api` và node `worker` của khách. Mỗi node cho bạn một tệp log đã sắp theo thời gian; để đọc
diễn biến, bạn cần **một** dòng thời gian. Bài này là trộn hai dãy đã sắp bằng hai con trỏ, và giữ thứ tự ổn định khi hai
dòng cùng thời điểm.

## Đề bài

Viết `merge_logs(a, b)` trong `starter/solution.py`:

- `a`, `b`: danh sách dòng log `(ts, message)`; `ts` là chuỗi ISO 8601 UTC cùng định dạng (vd. `"2026-12-20T03:15:07Z"`),
  nên so chuỗi là so thời gian. Mỗi danh sách **đã sắp** theo `ts` không giảm; có thể rỗng; có thể có nhiều dòng cùng
  `ts`.
- Trả **danh sách mới** gồm mọi dòng của `a` và `b`, sắp theo `ts` không giảm.
- Cùng `ts`: mọi dòng của `a` đứng trước mọi dòng của `b`; trong cùng một nguồn giữ nguyên thứ tự gốc.
- Không sửa `a`, `b`. `message` có thể chứa Unicode.

Ví dụ: `a = [("…:01Z", "api start"), ("…:05Z", "api err")]`, `b = [("…:01Z", "wk start"), ("…:03Z", "wk job")]` cho
`[a[0], b[0], b[1], a[1]]`.

## Tiêu chí đạt

`tests/test_merge_logs.py`:

- `test_cases`: 8 ca có biên (cả hai rỗng, một bên rỗng, một dòng mỗi bên, trùng `ts` giữa hai nguồn, trùng `ts` trong một
  nguồn, một bên toàn đứng trước, Unicode).
- `test_random_against_brute_force`: 300 cặp log ngẫu nhiên (seed cố định) so với lời giải tham chiếu.
- `test_perf`: `merge_logs` ở n = 200.000 dòng mỗi log xong trong 10 đơn vị máy, cần O(n + m).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Hai chỉ số `i`, `j`; mỗi bước lấy dòng nhỏ hơn và tiến chỉ số đó. Khi một bên hết, nối phần còn lại của bên kia.

### Gợi ý 2

Điều kiện lấy từ `a` là `a[i].ts <= b[j].ts` hay `<`? Câu trả lời quyết định thứ tự ổn định.
