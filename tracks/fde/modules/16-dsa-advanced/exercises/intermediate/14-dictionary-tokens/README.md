---
title: "Tách chuỗi lệnh dính liền theo từ điển"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm tokenize cần viết
  - path: tests/test_dictionary_tokens.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/intermediate/14-dictionary-tokens -q
complexity: "O(n·L)"
perf:
  - func: tokenize
    n: 20000
    units: 8
    complexity: "O(n·L)"
---

## Mục tiêu

Thiết bị cũ ở site khách ghi audit log mà mất hết khoảng trắng: `kubectlapplyfconfig…`. Bạn có từ điển các token hợp lệ và
cần tách lại để đọc. Một chuỗi có thể tách nhiều cách, nên phải có luật chọn rõ ràng. Bài này là "word break" bằng quy hoạch
động trên vị trí, với độ dài token bị chặn.

## Đề bài

Viết `tokenize(text, vocab)` trong `starter/solution.py`:

- `text`: chuỗi (có thể rỗng); `vocab`: list token (chuỗi khác rỗng, có thể lặp).
- Trả list token có nối lại đúng bằng `text`, mỗi token thuộc `vocab`, theo luật:
  1. số token **ít nhất**;
  2. nếu nhiều cách cùng ít nhất: chọn cách có token **đầu tiên dài nhất**; còn hoà thì token thứ hai dài nhất, và cứ thế.
- `text` rỗng trả `[]`. Không tách được trả `None`.
- `text` dài tới 20.000 ký tự: **không đệ quy** (bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến trình con).

Ví dụ: `tokenize("abcd", ["ab", "cd", "abc", "d"])` trả `["abc", "d"]` (hai cách đều 2 token, cách này có token đầu dài
hơn).

## Tiêu chí đạt

`tests/test_dictionary_tokens.py`:

- `test_cases`: 7 ca (chuỗi rỗng, từ điển rỗng, ví dụ thực tế, hoà ưu tiên token đầu dài, ít token nhất, không tách được,
  Unicode).
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với liệt kê mọi cách tách.
- `test_perf`: `tokenize` ở n = 20.000 ký tự, từ điển khoảng 3.000 token dài tối đa L = 12 xong trong 8 đơn vị máy, cần
  O(n·L). Test này chặn quy hoạch động thử mọi điểm cắt trước đó (O(n²)) và mọi cách liệt kê.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Gọi `best[i]` là số token ít nhất để tách `text[i:]`. Tính từ cuối về đầu, chỉ thử các token dài tối đa L.

### Gợi ý 2

Có `best` rồi thì dựng đáp án từ đầu: tại mỗi vị trí chọn token dài nhất mà phần còn lại vẫn đạt `best` tương ứng.
