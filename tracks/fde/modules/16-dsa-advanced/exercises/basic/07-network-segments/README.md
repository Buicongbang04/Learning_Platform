---
title: "Số phân đoạn mạng từ danh sách link"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm count_segments cần viết
  - path: tests/test_network_segments.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/07-network-segments -q
complexity: "O((n + m) α(n))"
perf:
  - func: count_segments
    n: 200000
    units: 10
    complexity: "O((n + m) α(n))"
---

## Mục tiêu

IT của khách xuất danh sách link giữa các thiết bị từ công cụ quản lý mạng (CSV hàng trăm nghìn dòng, có dòng lặp). Bạn
cần biết mạng chia thành bao nhiêu phân đoạn không nói chuyện được với nhau, để đặt agent thu thập ở mỗi phân đoạn. Bài này
là union-find (disjoint set union) với nén đường đi và hợp theo kích thước.

## Đề bài

Viết `count_segments(n, links)` trong `starter/solution.py`:

- Thiết bị đánh số `0 … n-1` (`n ≥ 0`); `links` là list cặp `(a, b)` hai chiều, có thể lặp, có thể là `(a, a)`.
- Chỉ số ngoài `0 … n-1` thì raise `ValueError`.
- Trả số thành phần liên thông (thiết bị không có link nào là một phân đoạn riêng).

Ví dụ: `count_segments(5, [(0, 1), (1, 2), (3, 4)])` trả `2`.

## Tiêu chí đạt

`tests/test_network_segments.py`:

- `test_cases`: 6 ca (không thiết bị, không link, ví dụ đề bài, tự nối, link lặp, có vòng); `test_invalid_link`: chỉ số
  ngoài phạm vi là `ValueError`.
- `test_random_against_brute_force`: 300 đồ thị ngẫu nhiên (seed cố định) so với BFS tham chiếu.
- `test_perf`: `count_segments` ở n = 200.000 thiết bị (khoảng 150.000 link) xong trong 10 đơn vị máy, cần O((n + m) α(n)).
  Test này chặn union-find không nén đường đi và không hợp theo kích thước (cây suy biến thành chuỗi, O(n·m)). BFS/DFS
  lặp O(n + m) cũng qua.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`find` lặp, trên đường đi gán thẳng cha về gốc (hoặc gán cha về ông: path halving). `union` treo cây nhỏ vào cây lớn.

### Gợi ý 2

Đếm: bắt đầu bằng `n`, mỗi lần `union` nối hai gốc khác nhau thì trừ 1.
