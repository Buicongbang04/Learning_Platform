---
title: "Thứ tự cài gói ở site air-gapped"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm install_order cần viết
  - path: tests/test_install_order.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/09-install-order -q
complexity: "O((n + m) log n)"
perf:
  - func: install_order
    n: 50000
    units: 15
    complexity: "O((n + m) log n)"
---

## Mục tiêu

Ở site air-gapped, installer cài gói từ bundle offline, không có trình quản lý gói nào giải phụ thuộc hộ. Thứ tự phải
**tái lập được** (hai lần cài ra đúng một thứ tự, để log so được với nhau) và khi bundle có vòng phụ thuộc thì phải nói rõ
vòng nào, không chỉ "lỗi". Bài này là topological sort (Kahn) với heap để phá hoà theo tên, cộng việc tìm ra một chu trình.

## Đề bài

Viết `install_order(deps)` trong `starter/solution.py`:

- `deps`: dict tên gói → list tên gói nó phụ thuộc (phải cài **trước**). Mọi gói đều là khoá; phụ thuộc có thể lặp.
- Phụ thuộc vào tên không phải khoá thì raise `ValueError` có tên gói thiếu.
- Trả list mọi gói theo thứ tự cài. Luật phá hoà: tại mỗi bước, trong các gói **đã sẵn sàng** (mọi phụ thuộc đã cài),
  cài gói có tên **nhỏ nhất** (so chuỗi của Python).
- Có vòng phụ thuộc thì raise `ValueError` có một dòng `chu trình: a -> b -> … -> a`, trong đó mỗi `x -> y` nghĩa là `x`
  phụ thuộc `y`, và đầu cuối trùng nhau. Bất kỳ chu trình có thật nào cũng được chấp nhận.

Ví dụ: `{"app": ["db", "cache"], "db": [], "cache": []}` cho `["cache", "db", "app"]`.

## Tiêu chí đạt

`tests/test_install_order.py`:

- `test_cases`: 6 ca (rỗng, một gói, ví dụ đề bài, phá hoà theo tên khi sẵn sàng, phụ thuộc lặp, Unicode).
- `test_cycle_reported`: 3 đồ thị có vòng (tự phụ thuộc, vòng ba gói, vòng ở nhánh sâu); thông báo phải chỉ ra một chu
  trình có thật. `test_unknown_dependency`: gói thiếu.
- `test_random_against_brute_force`: 300 đồ thị ngẫu nhiên (seed cố định), có và không có vòng, so với mô phỏng vét cạn.
- `test_perf`: `install_order` ở n = 50.000 gói (khoảng 150.000 phụ thuộc) xong trong 15 đơn vị máy, cần O((n + m) log n).
  Test này chặn lời giải mỗi bước quét lại mọi gói tìm gói sẵn sàng (O(n²)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Đếm số phụ thuộc chưa cài của mỗi gói (in-degree), giữ các gói về 0 trong một min-heap theo tên.

### Gợi ý 2

Khi heap rỗng mà còn gói chưa cài, mọi gói còn lại đều có phụ thuộc chưa cài nằm trong chính nhóm còn lại. Đi theo một
phụ thuộc chưa cài bất kỳ, lặp lại, tới khi gặp lại một gói đã đi qua.
