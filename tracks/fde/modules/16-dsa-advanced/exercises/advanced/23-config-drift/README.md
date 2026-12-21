---
title: "Drift cấu hình: khoảng cách sửa và chuỗi thao tác"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm drift_ops cần viết
  - path: tests/test_config_drift.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/23-config-drift -q
complexity: "O(n·m)"
perf:
  - func: drift_ops
    n: 800
    units: 25
    complexity: "O(n·m)"
---

## Mục tiêu

Sau sáu tháng vận hành, cấu hình ở site khách đã trôi khỏi cấu hình chuẩn của bản phát hành: có dòng bị sửa, dòng bị xoá,
dòng bị thêm tay. Báo cáo drift cần con số "cách chuẩn bao nhiêu thay đổi" **và** danh sách thay đổi cụ thể để IT của khách
duyệt. Bài này là edit distance (Levenshtein) trên dãy token, có dựng lại chuỗi thao tác, khác bài diff ở chỗ "sửa" một dòng
chỉ tốn một thao tác.

## Đề bài

Viết `drift_ops(expected, actual)` trong `starter/solution.py`:

- `expected`, `actual`: list token (chuỗi), có thể rỗng, có thể lặp.
- Thao tác: `("keep", x)` (giữ, chi phí 0, phải là cùng một token ở hai bên), `("sub", x, y)` (sửa `x` thành `y`, chi phí 1),
  `("del", x)` (xoá, chi phí 1), `("ins", y)` (thêm, chi phí 1).
- Trả `(chi phí, ops)` sao cho: lấy phần "trước" của ops (`keep`, `sub`, `del`) theo thứ tự được đúng `expected`; lấy phần
  "sau" (`keep`, `sub`, `ins`) được đúng `actual`; chi phí bằng số thao tác khác `keep` và **nhỏ nhất có thể**.
- Nhiều chuỗi thao tác cùng tối ưu thì chuỗi nào cũng được.
- Không đệ quy (kể cả có nhớ): n + m có thể vượt 1.600 và bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến trình con.

Ví dụ: `["port=80", "tls=on", "log=info"]` so với `["port=80", "tls=off", "log=info"]`: chi phí `1`, ops
`[("keep", "port=80"), ("sub", "tls=on", "tls=off"), ("keep", "log=info")]`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_config_drift.py` kiểm ba điều trên (không so với một chuỗi cố định):

- `test_cases`: 7 ca (cả hai rỗng, chỉ thêm, chỉ xoá, ví dụ đề bài, lệch một vị trí, token lặp, Unicode).
- `test_long_files_need_iteration`: hai tệp 1.100 dòng (n + m = 2.200), đệ quy có nhớ vỡ giới hạn đệ quy ở đây.
- `test_random_against_brute_force`: 300 cặp ngẫu nhiên (seed cố định), chi phí so với edit distance tính độc lập.
- `test_perf`: `drift_ops` ở n = m = 800 token (80 dòng bị sửa) xong trong 25 đơn vị máy, cần O(n·m). Test này chặn lời
  giải thử mọi cách không nhớ kết quả (số cách tăng theo hàm mũ); bản có nhớ viết bằng đệ quy vỡ giới hạn đệ quy.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`D[i][j]` = chi phí nhỏ nhất biến `expected[:i]` thành `actual[:j]`. Ba nước đi vào ô `(i, j)` tương ứng `del`, `ins` và
`keep`/`sub`.

### Gợi ý 2

Giữ cả bảng, đi ngược từ `(n, m)` về `(0, 0)` theo ô đã cho giá trị nhỏ nhất, rồi đảo ngược danh sách thao tác.
