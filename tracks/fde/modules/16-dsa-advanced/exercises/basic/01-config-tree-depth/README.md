---
title: "Độ sâu của cây cấu hình lồng nhau"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm config_depth cần viết
  - path: tests/test_config_tree_depth.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/01-config-tree-depth -q
complexity: "O(n)"
perf:
  - func: config_depth
    n: 200000
    units: 12
    complexity: "O(n)"
---

## Mục tiêu

Hệ thống cấu hình của khách cho phép include lồng nhau, và một công cụ sinh cấu hình tự động đã tạo ra cây sâu tới hàng
chục nghìn tầng. Parser của sản phẩm có giới hạn độ sâu; trước khi nạp, bạn cần đo độ sâu thật. Bài này là duyệt cây
**bằng vòng lặp với stack tường minh**, vì đệ quy chết ở khoảng 1.000 tầng.

## Đề bài

Viết `config_depth(root)` trong `starter/solution.py`:

- Mỗi node có `name` (chuỗi) và `children` (list các node con, có thể rỗng). `root` là node gốc hoặc `None`.
- Trả số node trên đường dài nhất từ gốc tới một lá: cây rỗng là `0`, chỉ có gốc là `1`.
- **Không đệ quy:** bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến trình con trước khi gọi hàm, và có cây sâu 5.000
  và 100.000 tầng.

Ví dụ: gốc có hai con `a`, `b`; `a` có con `a1` thì độ sâu là `3`.

## Tiêu chí đạt

`tests/test_config_tree_depth.py`:

- `test_cases`: 6 ca (rỗng, một node, cây rộng, nhánh lệch, tên Unicode, chuỗi sâu 5.000 tầng).
- `test_random_against_brute_force`: 200 cây ngẫu nhiên (seed cố định) so với lời giải đệ quy tham chiếu.
- `test_perf`: `config_depth` ở n = 200.000 node (sâu 100.001 tầng) xong trong 12 đơn vị máy, cần O(n). Test này chặn lời
  giải đi ngược từ mỗi lá lên gốc (O(n·độ sâu)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Stack chứa cặp `(node, độ sâu của node)`. Lấy một cặp ra, cập nhật đáp án, đẩy các con với độ sâu + 1.

### Gợi ý 2

BFS theo tầng cũng được: số tầng đã đi qua chính là độ sâu.
