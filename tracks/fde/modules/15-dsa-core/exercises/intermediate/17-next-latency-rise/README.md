---
title: "Bao lâu nữa độ trễ tăng lên"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm next_rise cần viết
  - path: tests/test_next_latency_rise.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/17-next-latency-rise -q
complexity: "O(n)"
perf:
  - func: next_rise
    n: 500000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Khi phân tích sự cố chậm dần, đội vận hành của khách hỏi: "sau mỗi phút đo, phải chờ bao nhiêu phút thì độ trễ cao hơn?".
Phút nào chờ lâu là phút hệ thống đang "đỡ" được tải. Bài này là monotonic stack: mỗi phần tử vào và ra stack đúng một
lần, nên O(n) dù nhìn như hai vòng lặp lồng.

## Đề bài

Viết `next_rise(latencies)` trong `starter/solution.py`:

- `latencies`: danh sách số nguyên (ms), mỗi phần tử là một phút đo, có thể rỗng, có thể trùng.
- Trả danh sách cùng độ dài; phần tử `i` là số phút `d > 0` nhỏ nhất sao cho `latencies[i + d] > latencies[i]`
  (**lớn hơn hẳn**, bằng không tính). Không có phút nào như vậy thì `0`.
- Không sửa `latencies`.

Ví dụ: `next_rise([73, 74, 75, 71, 69, 72, 76, 73])` trả `[1, 1, 4, 2, 1, 1, 0, 0]`.

## Tiêu chí đạt

`tests/test_next_latency_rise.py`:

- `test_cases`: 7 ca có biên (rỗng, một phần tử, tăng dần, giảm dần, toàn bằng nhau, có số bằng nhau xen giữa).
- `test_random_against_brute_force`: 300 dãy ngẫu nhiên (seed cố định) so với vét cạn.
- `test_perf`: `next_rise` ở n = 500.000 phút xong trong 10 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Giữ stack các **chỉ số** chưa tìm được phút cao hơn. Giá trị tại các chỉ số trong stack có tính chất gì?

### Gợi ý 2

Mỗi chỉ số được push một lần và pop tối đa một lần. Đếm tổng số thao tác thay vì nhìn số vòng lặp lồng nhau.
