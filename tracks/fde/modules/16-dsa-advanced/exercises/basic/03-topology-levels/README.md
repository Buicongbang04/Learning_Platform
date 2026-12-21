---
title: "Liệt kê thiết bị mạng theo tầng"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm level_order cần viết
  - path: tests/test_topology_levels.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/03-topology-levels -q
complexity: "O(n)"
perf:
  - func: level_order
    n: 500000
    units: 8
    complexity: "O(n)"
---

## Mục tiêu

Trước khi đổi cấu hình VLAN ở site khách, đội mạng muốn danh sách thiết bị theo tầng tính từ switch lõi: tầng nào xong mới
làm tầng dưới. Bài này là duyệt cây theo chiều rộng (BFS) và chi phí thật của hàng đợi trong Python.

## Đề bài

Viết `level_order(root)` trong `starter/solution.py`:

- Mỗi node có `name` (chuỗi, có thể trùng) và `children` (list node con theo thứ tự). `root` là node gốc hoặc `None`.
- Trả list các tầng; tầng `d` là list `name` của mọi node cách gốc `d` cạnh, theo thứ tự trái sang phải (thứ tự BFS khi
  thăm con theo đúng thứ tự trong `children`). Cây rỗng trả `[]`.

Ví dụ: `core` có con `dist-a` (con `acc-1`, `acc-2`) và `dist-b` (con `acc-3`) cho
`[["core"], ["dist-a", "dist-b"], ["acc-1", "acc-2", "acc-3"]]`.

## Tiêu chí đạt

`tests/test_topology_levels.py`:

- `test_cases`: 5 ca (rỗng, một node, ví dụ đề bài, nhánh lệch, tên Unicode trùng nhau).
- `test_random_against_brute_force`: 200 cây ngẫu nhiên (seed cố định) so với lời giải tham chiếu.
- `test_perf`: `level_order` ở n = 500.000 node (một switch lõi nối 250.000 switch) xong trong 8 đơn vị máy, cần O(n). Test
  này chặn hàng đợi bằng `list.pop(0)` (mỗi lần lấy O(độ dài hàng đợi), tổng O(n²)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`collections.deque` với `popleft`, hoặc xử lý từng tầng như một list rồi dựng list tầng kế tiếp.
