---
title: "Gộp sự kiện nhiều nguồn lệch đồng hồ, khử trùng theo id"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm merge_events cần viết
  - path: tests/test_skewed_event_merge.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/21-skewed-event-merge -q
complexity: "O(N log N)"
perf:
  - func: merge_events
    n: 200000
    units: 25
    complexity: "O(N log N)"
---

## Mục tiêu

Khi điều tra sự cố ở khách, bạn có sự kiện từ gateway, worker và message queue. Đồng hồ các máy lệch nhau (máy không có NTP
vì site air-gapped), và queue at-least-once gửi lại cùng một sự kiện nhiều lần. Bài này ghép: hiệu chỉnh thời gian, trộn,
và khử trùng theo id **trong một cửa sổ thời gian** (sự kiện cùng id rất lâu sau đó là lần chạy lại thật, phải giữ).

## Đề bài

Viết `merge_events(sources, window)` trong `starter/solution.py`:

- `sources`: list nguồn `(name, offset, events)`; `offset` là số giây cộng vào mọi thời điểm của nguồn đó để về đồng hồ
  chuẩn (có thể âm). `events` là list `(ts, event_id)` (giây, số nguyên; id là chuỗi), đã sắp theo `ts` của nguồn.
- `window ≥ 0` giây, âm thì `ValueError`.
- Bước 1, trộn: mọi sự kiện với thời điểm đã hiệu chỉnh `ts + offset`, sắp theo thời điểm hiệu chỉnh; cùng thời điểm thì
  nguồn có chỉ số nhỏ hơn trước, cùng nguồn thì giữ thứ tự gốc.
- Bước 2, khử trùng theo thứ tự đã trộn: một sự kiện bị **bỏ** khi lần **được giữ** gần nhất của cùng `event_id` có thời
  điểm hiệu chỉnh cách nó **≤ `window`** giây. Lần bị bỏ không tính làm mốc.
- Trả list `(ts đã hiệu chỉnh, event_id, name)` của các sự kiện được giữ.

Ví dụ: `gateway` lệch 0 có `(100, e1)`, `(130, e2)`; `worker` lệch −20 có `(115, e1)`, `(300, e3)`; `window = 10`: trộn ra
`(95, e1, worker)`, `(100, e1, gateway)`, `(130, e2, gateway)`, `(280, e3, worker)`; `(100, e1)` bị bỏ vì cách lần giữ
`(95, e1)` 5 giây.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_skewed_event_merge.py`:

- `test_cases`: 7 ca (không nguồn, nguồn rỗng, ví dụ đề bài, cửa sổ tính từ lần được giữ, hoà theo chỉ số nguồn, lệch một
  giờ, Unicode); `test_negative_window`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với lời giải tham chiếu.
- `test_perf`: `merge_events` ở N = n = 200.000 sự kiện trên 5 nguồn trong một ngày, `window = 3.600`, xong trong 25 đơn vị
  máy, cần O(N log N). Test này chặn lời giải mỗi sự kiện nhìn ngược lại mọi sự kiện đã giữ trong cửa sổ để tìm cùng id
  (O(N × số sự kiện trong cửa sổ)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Trộn: gắn mỗi sự kiện bộ khoá `(ts hiệu chỉnh, chỉ số nguồn, vị trí)` rồi sắp, hoặc trộn k dãy bằng heap như bài 12.

### Gợi ý 2

Khử trùng chỉ cần nhớ, với mỗi id, thời điểm của lần được giữ gần nhất.
