---
title: "Dựng phiên người dùng từ log nhiều định dạng"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm sessions cần viết
  - path: tests/test_user_sessions.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/20-user-sessions -q
complexity: "O(N log N)"
perf:
  - func: sessions
    n: 100000
    units: 40
    complexity: "O(N log N)"
---

## Mục tiêu

Khách hỏi "mỗi ngày có bao nhiêu phiên làm việc, mỗi phiên dài bao lâu" để tính license theo phiên. Log đến từ hai thế hệ
gateway: bản cũ ghi dòng chữ `key=value`, bản mới ghi JSON, lẫn với dòng hỏng do rotate log cắt giữa chừng. Bài này là bài
thực tế: parse chịu lỗi, gom theo user bằng bảng băm, sắp theo thời gian rồi cắt phiên theo khoảng lặng.

## Đề bài

Viết `sessions(lines, gap)` trong `starter/solution.py`:

- `lines`: list dòng log, **không** theo thứ tự thời gian. Dòng chỉ có khoảng trắng bị bỏ qua (không tính là hỏng).
- Hai định dạng hợp lệ:
  1. **Dòng chữ:** token đầu là thời điểm UTC đúng dạng `YYYY-MM-DDTHH:MM:SSZ` (vd. `2026-12-20T10:00:00Z`), các token sau
     (tách theo khoảng trắng) dạng `key=value`; cần có `user=<tên>` với tên khác rỗng. Mọi dạng thời điểm khác (không có
     `Z`, có `+07:00`, thiếu giờ, dạng gọn) là dòng hỏng. Token không có `=` bị bỏ qua.
  2. **JSON:** dòng (sau khi bỏ khoảng trắng đầu) bắt đầu bằng `{`, là một object JSON có `"ts"` là số nguyên (không
     phải `true`/`false`, không phải chuỗi; giây Unix) và `"user"` là chuỗi khác rỗng.
- Mọi dòng khác (parse lỗi, thời điểm sai như tháng 13, thiếu hay rỗng `user`, JSON không phải object) là **dòng hỏng**.
- Phiên: gom sự kiện hợp lệ theo `user`, sắp theo thời gian; sự kiện cách sự kiện trước của cùng user **lớn hơn hẳn**
  `gap` giây thì mở phiên mới (cách đúng `gap` vẫn cùng phiên). `gap ≥ 0`, âm thì `ValueError`.
- Trả `(phiên, số dòng hỏng)`; `phiên` là list bộ `(user, start, end, count)` (giây Unix của sự kiện đầu, cuối, số sự kiện),
  sắp theo `user` rồi `start`.

Ví dụ: alice lúc 0, 100, 1000, 1600 giây (gap 600) cho hai phiên `(alice, 0, 100, 2)` và `(alice, 1000, 1600, 2)`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_user_sessions.py`:

- `test_cases`: 7 ca (rỗng, ví dụ đề bài, khoảng lặng đúng bằng `gap`, vượt `gap`, không theo thứ tự và trùng thời điểm,
  mười kiểu dòng hỏng gồm ngày không có giờ, dạng gọn không dấu gạch, múi giờ `+07:00`, giờ không có múi, `user=` rỗng,
  Unicode); `test_negative_gap`. Mọi lời gọi chạy với múi giờ máy là `Asia/Ho_Chi_Minh` (`TZ`), nên đổi thời điểm theo giờ
  địa phương thay vì UTC sẽ lệch 7 tiếng.
- `test_random_against_brute_force`: 200 log ngẫu nhiên (seed cố định) so với lời giải tham chiếu.
- `test_perf`: `sessions` ở N = n = 100.000 dòng (500 user, khoảng 30.000 phiên) xong trong 40 đơn vị máy, cần O(N log N).
  Giới hạn rộng để parse bằng `datetime.strptime` (chậm hơn `fromisoformat` vài lần) vẫn qua. Test này chặn lời giải mỗi sự
  kiện tìm phiên của user bằng cách quét danh sách mọi phiên (O(N × số phiên)).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Viết hai hàm parse riêng trả `(user, ts)` hoặc `None`, bắt đúng các ngoại lệ cần bắt (`ValueError`, cả
`json.JSONDecodeError` là lớp con của nó). Kiểm kiểu sau khi parse JSON: `isinstance(True, int)` là `True`.

### Gợi ý 2

`dict` user → list thời điểm; sắp từng list; một lượt cắt phiên. Đừng sắp toàn bộ log theo thời gian rồi mới gom.
