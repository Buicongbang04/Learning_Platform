---
title: "Đường độ trễ nhỏ nhất giữa hai site"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm min_latency cần viết
  - path: tests/test_site_latency.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/10-site-latency -q
complexity: "O((n + m) log n)"
perf:
  - func: min_latency
    n: 50000
    units: 15
    complexity: "O((n + m) log n)"
---

## Mục tiêu

Khách có hàng chục nghìn chi nhánh nối bằng các đường WAN có độ trễ đo được. Bạn cần biết bản cập nhật đi từ site trung
tâm tới một chi nhánh xa nhất mất tối thiểu bao lâu qua đường tốt nhất. Bài này là Dijkstra với heap, trên đồ thị cỡ thật
(10⁵ cạnh).

## Đề bài

Viết `min_latency(n, links, src, dst)` trong `starter/solution.py`:

- Site đánh số `0 … n-1`. `links` là list bộ ba `(a, b, ms)`: đường **hai chiều** giữa `a` và `b`, độ trễ `ms` là số
  nguyên ≥ 0. Có thể có nhiều đường giữa cùng một cặp, có thể có `a == b`.
- Chỉ số ngoài `0 … n-1` (kể cả `src`, `dst`) hay độ trễ âm thì raise `ValueError`.
- Trả tổng độ trễ nhỏ nhất của một đường đi từ `src` tới `dst`; không có đường thì trả `-1`. `src == dst` thì trả `0`.

Ví dụ: 4 site, đường `0–1` 5 ms, `1–3` 5 ms, `0–2` 1 ms, `2–3` 2 ms: từ 0 tới 3 trả `3`.

## Tiêu chí đạt

`tests/test_site_latency.py`:

- `test_cases`: 7 ca (cùng site, không nối, ví dụ đề bài, đường song song, độ trễ 0, hai phân đoạn, hai chiều);
  `test_invalid_input`: chỉ số ngoài phạm vi, độ trễ âm.
- `test_random_against_brute_force`: 300 đồ thị nhỏ ngẫu nhiên (seed cố định) so với Floyd–Warshall.
- `test_perf`: `min_latency` ở n = 50.000 site (khoảng 100.000 đường) xong trong 15 đơn vị máy, cần O((n + m) log n). Test
  này chặn Dijkstra chọn đỉnh gần nhất bằng cách quét mảng (O(n²)) và Bellman–Ford (O(n·m), kể cả bản dừng sớm khi một
  lượt không đổi gì: đường ngắn nhất ở đây dài 50.000 bước). SPFA (Bellman–Ford với hàng đợi) **không** bị chặn trên dữ
  liệu này dù trường hợp xấu của nó là O(n·m).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`heapq` không có "giảm khoá". Đẩy bản ghi mới mỗi khi tìm được khoảng cách tốt hơn, và bỏ qua bản ghi cũ khi lấy ra
(khoảng cách trong heap lớn hơn khoảng cách đã biết).

### Gợi ý 2

Dừng ngay khi lấy `dst` ra khỏi heap.
