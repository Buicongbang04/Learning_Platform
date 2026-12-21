---
title: "Diff hai tệp cấu hình với ít thay đổi nhất"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm config_diff cần viết
  - path: tests/test_config_diff.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/16-config-diff -q
complexity: "O(n·m)"
perf:
  - func: config_diff
    n: 1200
    units: 25
    complexity: "O(n·m)"
---

## Mục tiêu

Máy khách không có `git` hay `diff`, chỉ có Python. Bạn cần so cấu hình đang chạy với cấu hình của bản phát hành và gửi
cho IT của khách danh sách thay đổi ngắn nhất có thể. Bài này là longest common subsequence (LCS) bằng quy hoạch động hai
chiều, rồi đi ngược bảng để dựng diff.

## Đề bài

Viết `config_diff(old, new)` trong `starter/solution.py`:

- `old`, `new`: list dòng (chuỗi), có thể rỗng, có thể có dòng lặp.
- Trả list cặp `(op, line)`, `op` là `" "` (giữ), `"-"` (xoá khỏi `old`) hoặc `"+"` (thêm từ `new`), sao cho:
  1. lấy các dòng có `op` là `" "` hoặc `"-"` theo thứ tự thì được đúng `old`;
  2. lấy các dòng có `op` là `" "` hoặc `"+"` theo thứ tự thì được đúng `new`;
  3. số dòng giữ (`" "`) **lớn nhất có thể** (bằng độ dài LCS), tức số dòng `-` và `+` ít nhất.
- Nhiều diff cùng tối ưu thì diff nào cũng được.
- Không dùng đệ quy (kể cả đệ quy có nhớ): n + m có thể vượt 2.000 và bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến
  trình con. Không dùng `difflib`: nó không bảo đảm diff ngắn nhất.

Ví dụ: `old = ["host: x", "port: 80", "tls: off"]`, `new = ["host: x", "port: 443", "tls: off"]` cho
`[(" ", "host: x"), ("-", "port: 80"), ("+", "port: 443"), (" ", "tls: off")]` (đổi thứ tự `-`/`+` cũng đúng).

## Tiêu chí đạt

`tests/test_config_diff.py` kiểm ba điều trên (không so với một diff cố định):

- `test_cases`: 7 ca (cả hai rỗng, chỉ thêm, chỉ xoá, giống hệt, ví dụ đề bài, dòng lặp, Unicode).
- `test_random_against_brute_force`: 300 cặp ngẫu nhiên (seed cố định), số dòng giữ so với LCS tính độc lập.
- `test_perf`: `config_diff` ở n = m = 1200 dòng xong trong 25 đơn vị máy, cần O(n·m). Test này chặn lời giải thử mọi cách
  không nhớ kết quả (số cách tăng theo hàm mũ); bản có nhớ viết bằng đệ quy thì vỡ giới hạn đệ quy ở các ca lớn.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`L[i][j]` = độ dài LCS của `old[i:]` và `new[j:]`. Tính từ cuối, rồi đi từ `(0, 0)`: hai dòng bằng nhau thì giữ; ngược
lại đi theo hướng có `L` lớn hơn.
