---
title: "Cửa sổ log ngắn nhất có đủ các service"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm shortest_cover cần viết
  - path: tests/test_shortest_service_window.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/12-shortest-service-window -q
complexity: "O(n)"
perf:
  - func: shortest_cover
    n: 200000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Một request đi qua nhiều service ở site khách nhưng không có trace id. Để dựng lại một lần chạy, bạn tìm **đoạn log liên
tiếp ngắn nhất** có ít nhất một dòng của mỗi service cần quan tâm. Bài này là "minimum window": sliding window hai con trỏ
với bộ đếm, co trái hết mức mỗi khi cửa sổ đã đủ.

## Đề bài

Viết `shortest_cover(events, required)` trong `starter/solution.py`:

- `events`: danh sách tên service theo thứ tự dòng log (chuỗi; một service có thể xuất hiện nhiều lần; có service không
  thuộc `required`).
- `required`: tập (`set`) tên service cần có. Rỗng thì raise `ValueError`.
- Trả `(start, end)` (**gồm cả hai đầu**) của đoạn `events[start..end]` ngắn nhất chứa mọi service trong `required`.
  Nhiều đoạn cùng ngắn nhất: chọn `start` nhỏ nhất. Không có đoạn nào (thiếu service) thì trả `None`.

Ví dụ: `shortest_cover(["api", "db", "api", "cache", "db"], {"db", "cache"})` trả `(3, 4)`.

## Tiêu chí đạt

`tests/test_shortest_service_window.py`:

- `test_cases`: 8 ca có biên (rỗng, thiếu service, một service, đoạn là cả dãy, hoà chọn đoạn đầu, service lặp trong
  đoạn, tên Unicode).
- `test_empty_required`: `required` rỗng là `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với vét cạn.
- `test_perf`: `shortest_cover` ở n = 200.000 dòng với 50 service cần có xong trong 10 đơn vị máy, cần O(n). Test này
  chặn lời giải O(n²) (quét lại từ mỗi điểm đầu); một lời giải O(n·k) kiểm "đủ chưa" bằng cách duyệt lại cả `required`
  mỗi bước, hay một lời giải O(n) với hằng số nặng hơn nhiều lần, có thể qua hoặc trượt tuỳ máy.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Giữ `count[service]` trong cửa sổ và số service bắt buộc đã đủ (`have`). Kiểm "đủ chưa" bằng so `have` với
`len(required)`, không duyệt lại cả tập mỗi bước.

### Gợi ý 2

Mỗi con trỏ chỉ tiến, không lùi: tổng số bước là O(n).
