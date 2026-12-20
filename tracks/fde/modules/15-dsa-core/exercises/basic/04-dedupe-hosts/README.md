---
title: "Khử trùng danh sách hostname, giữ thứ tự"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm dedupe_hosts cần viết
  - path: tests/test_dedupe_hosts.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/04-dedupe-hosts -q
complexity: "O(n)"
perf:
  - func: dedupe_hosts
    n: 200000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

IT của khách gửi danh sách máy cần cài agent, gộp từ ba nguồn (CMDB, Excel, DNS). Có máy lặp lại với chữ hoa khác nhau
hay dấu chấm cuối (`DB01.corp.local.`). Thứ tự quan trọng vì đó là thứ tự cài theo đợt. Bài này là khử trùng giữ thứ tự
bằng tập băm, và tập định nghĩa "hai tên là một máy" cho đúng.

## Đề bài

Viết `dedupe_hosts(names)` trong `starter/solution.py`:

1. Mỗi tên được bỏ khoảng trắng hai đầu (`str.strip()`). Tên rỗng sau bước này bị bỏ.
2. Hai tên là một máy khi **khoá** của chúng bằng nhau: khoá = tên đã strip, bỏ **mọi** dấu `.` ở cuối, rồi
   `str.lower()`.
3. Giữ lần xuất hiện **đầu tiên** của mỗi máy, trả tên đã strip của lần đó (giữ nguyên chữ hoa và dấu chấm cuối của nó).
4. Thứ tự kết quả theo thứ tự xuất hiện đầu tiên. Không sửa `names`.

Ví dụ: `dedupe_hosts([" web01 ", "DB01.corp.", "Web01", "db01.corp", ""])` trả `["web01", "DB01.corp."]`.

## Tiêu chí đạt

`tests/test_dedupe_hosts.py`:

- `test_cases`: 9 ca có biên (rỗng, một tên, chữ hoa, dấu chấm cuối, khoảng trắng, tên chỉ có khoảng trắng, Unicode
  như `MÁY-Ă`, giữ lần đầu).
- `test_random_against_brute_force`: 300 danh sách ngẫu nhiên (seed cố định) so với lời giải vét cạn.
- `test_perf`: `dedupe_hosts` ở n = 200.000 tên xong trong 10 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

`x in some_list` là O(n). `x in some_set` trung bình O(1).

### Gợi ý 2

Bạn cần hai thứ: tập các khoá đã gặp (để kiểm) và danh sách kết quả (để giữ thứ tự).
