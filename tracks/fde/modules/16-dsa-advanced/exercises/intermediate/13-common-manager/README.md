---
title: "Người leo thang chung gần nhất trong sơ đồ tổ chức"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm common_manager cần viết
  - path: tests/test_common_manager.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/13-common-manager -q
complexity: "O((n + q) log n)"
perf:
  - func: common_manager
    n: 50000
    units: 20
    complexity: "O((n + q) log n)"
---

## Mục tiêu

Hai yêu cầu thay đổi từ hai phòng ban của khách mâu thuẫn nhau. Người có quyền quyết là cấp trên chung **gần nhất** của
hai người đề xuất. Công cụ escalation của bạn phải trả lời câu này cho hàng chục nghìn cặp trên sơ đồ tổ chức đã đồng bộ
từ hệ thống nhân sự (có nhánh rất sâu do dữ liệu cũ). Bài này là LCA (lowest common ancestor) với binary lifting.

## Đề bài

Viết `common_manager(manager, queries)` trong `starter/solution.py`:

- `manager`: dict tên nhân viên → tên cấp trên trực tiếp; đúng một người có cấp trên `None` (gốc). Đảm bảo không có vòng.
- `queries`: list cặp `(a, b)`. Tên không có trong `manager` thì raise `ValueError`.
- Trả list cùng độ dài; phần tử thứ `i` là người **sâu nhất** (xa gốc nhất) vừa là `a` hoặc cấp trên (trực tiếp hay gián
  tiếp) của `a`, vừa là `b` hoặc cấp trên của `b`. Một người là cấp trên của chính mình theo nghĩa này: `(x, x)` trả `x`;
  nếu `b` là cấp trên của `a` thì trả `b`.
- Sơ đồ có thể sâu hàng chục nghìn tầng: **không đệ quy** (bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến trình con).

Ví dụ: `dev-1` báo cáo `dev-lead`, `dev-lead` và `ops-lead` báo cáo `cto`: cặp `("dev-1", "ops-lead")` trả `"cto"`.

## Tiêu chí đạt

`tests/test_common_manager.py`:

- `test_cases`: 7 ca (không câu hỏi, cùng cấp trên, ví dụ đề bài, qua gốc, một người là cấp trên người kia, cùng một
  người, gốc); `test_unicode_and_unknown`: tên Unicode, tên lạ là `ValueError`.
- `test_random_against_brute_force`: 200 sơ đồ ngẫu nhiên × 10 câu hỏi (seed cố định) so với đi ngược lên gốc.
- `test_perf`: `common_manager` ở n = 50.000 người (nhánh sâu 25.000 tầng) và 50.000 câu hỏi xong trong 20 đơn vị máy, cần
  O((n + q) log n). Test này chặn lời giải đi ngược lên gốc cho mỗi câu hỏi (O(q·độ sâu)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Tính độ sâu mỗi người bằng BFS từ gốc. `up[j][v]` là cấp trên thứ 2ʲ của `v`, dựng từ `up[j-1]`.

### Gợi ý 2

Đưa người sâu hơn lên cùng độ sâu bằng các bước 2ʲ, rồi cùng nhảy lên những bước mà hai bên **chưa** gặp nhau; cấp trên
trực tiếp của điểm dừng là đáp án.
