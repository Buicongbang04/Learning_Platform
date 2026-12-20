---
title: "Đoạn mã kích hoạt dài nhất không lặp ký tự"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm longest_unique_run cần viết
  - path: tests/test_longest_unique_run.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/11-longest-unique-run -q
complexity: "O(n)"
perf:
  - func: longest_unique_run
    n: 200000
    units: 8
    complexity: "O(n)"
---

## Mục tiêu

Bộ sinh mã kích hoạt bản quyền ở site của khách bị nghi lỗi: chuỗi sinh ra lặp ký tự sớm hơn bình thường. Để có bằng
chứng, bạn đo **đoạn liên tiếp dài nhất không có ký tự lặp** trên chuỗi dài vài trăm nghìn ký tự. Bài này là sliding window
có kích thước thay đổi: mở rộng bên phải, co bên trái khi gặp ký tự trùng, nhảy thẳng tới vị trí cần thay vì co từng bước.

## Đề bài

Viết `longest_unique_run(s)` trong `starter/solution.py`:

- `s`: chuỗi bất kỳ, có thể rỗng, có thể chứa mọi ký tự Unicode (mỗi phần tử của chuỗi Python là một ký tự).
- Trả `(start, length)`: đoạn `s[start : start + length]` không có ký tự nào xuất hiện hai lần và `length` lớn nhất.
- Nhiều đoạn cùng dài nhất: chọn `start` nhỏ nhất. `s` rỗng: trả `(0, 0)`.

Ví dụ: `longest_unique_run("abcabcbb")` trả `(0, 3)`; `longest_unique_run("pwwkew")` trả `(2, 3)`.

## Tiêu chí đạt

`tests/test_longest_unique_run.py`:

- `test_cases`: 9 ca có biên (rỗng, một ký tự, toàn một ký tự, không lặp, lặp ở cuối, hoà chọn đoạn đầu, khoảng trắng,
  chữ Việt có dấu, emoji).
- `test_random_against_brute_force`: 300 chuỗi ngẫu nhiên (seed cố định) so với vét cạn.
- `test_perf`: `longest_unique_run` ở n = 200.000 ký tự (hầu hết khác nhau) xong trong 8 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Nhớ vị trí gần nhất của mỗi ký tự. Khi gặp lại ký tự `c` nằm **trong** cửa sổ hiện tại, cạnh trái nhảy tới ngay sau lần
gặp trước của `c`.

### Gợi ý 2

Lần gặp trước nằm **ngoài** cửa sổ thì không được kéo cạnh trái lùi lại.
