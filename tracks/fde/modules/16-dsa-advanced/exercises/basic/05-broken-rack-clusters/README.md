---
title: "Đếm cụm node hỏng trên sơ đồ rack"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm count_clusters cần viết
  - path: tests/test_broken_rack_clusters.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/05-broken-rack-clusters -q
complexity: "O(n)"
perf:
  - func: count_clusters
    n: 360000
    units: 12
    complexity: "O(n)"
---

## Mục tiêu

Phòng máy của khách báo nhiều node GPU mất kết nối. Sơ đồ rack cho biết node nào hỏng; các node hỏng **kề nhau** thường
chung một nguyên nhân (một switch top-of-rack, một PDU), nên số cụm là số sự cố cần mở ticket. Bài này là đếm thành phần
liên thông trên lưới bằng BFS/DFS **lặp**.

## Đề bài

Viết `count_clusters(grid)` trong `starter/solution.py`:

- `grid`: list chuỗi cùng độ dài; ký tự `#` là node hỏng, ký tự khác là node tốt. Có thể rỗng.
- Hai node hỏng cùng cụm khi đi được từ node này sang node kia qua các node hỏng **kề cạnh** (trên, dưới, trái, phải;
  chéo không tính).
- Trả số cụm.
- Một cụm có thể dài hàng trăm nghìn ô (đường dây ngoằn ngoèo): **không đệ quy** (bộ chấm đặt giới hạn đệ quy 1.000 tầng
  trong tiến trình con trước khi gọi hàm).

Ví dụ: `["##.", "#..", "..#"]` có `2` cụm.

## Tiêu chí đạt

`tests/test_broken_rack_clusters.py`:

- `test_cases`: 8 ca (rỗng, không hỏng, một ô, chéo không nối, hai cụm, vòng kín, chữ U, đường rắn dài).
- `test_random_against_brute_force`: 300 lưới ngẫu nhiên (seed cố định) so với lời giải tham chiếu.
- `test_perf`: `count_clusters` ở n = 360.000 ô (lưới 600 × 600, một cụm hình rắn) xong trong 12 đơn vị máy, cần O(n).
  Test này chặn lời giải lan nhãn lặp đi lặp lại trên cả lưới tới khi ổn định (O(n × chiều dài cụm)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Duyệt mọi ô; gặp ô hỏng chưa thăm thì tăng bộ đếm và lan ra cả cụm bằng stack hoặc `deque`, đánh dấu đã thăm.
