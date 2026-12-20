---
title: "Nhóm tên tệp bị xáo chữ"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm group_names cần viết
  - path: tests/test_group_filenames.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/09-group-filenames -q
complexity: "O(n·k log k)"
perf:
  - func: group_names
    n: 100000
    units: 10
    complexity: "O(n·k log k)"
---

## Mục tiêu

Công cụ đồng bộ cũ của khách đổi tên tệp bằng cách xáo trộn ký tự (một "tính năng ẩn danh" tự chế). Bạn cần gom các tệp
có cùng bộ ký tự để đối chiếu với bản gốc. Bài này là nhóm theo **khoá chuẩn hoá** trong bảng băm, cộng một chi tiết hay
bị quên với tên tiếng Việt: cùng một chữ có thể được mã hoá Unicode theo hai cách.

## Đề bài

Viết `group_names(names)` trong `starter/solution.py`:

- `names`: danh sách tên tệp (chuỗi), có thể trùng, có thể rỗng.
- Hai tên cùng nhóm khi, sau khi chuẩn hoá Unicode `unicodedata.normalize("NFC", tên)`, chúng là hoán vị ký tự của nhau.
  Phân biệt chữ hoa và chữ thường (hệ thống tệp của khách phân biệt).
- Trả danh sách các nhóm; mỗi nhóm là danh sách **tên gốc** (chưa chuẩn hoá) theo thứ tự xuất hiện; các nhóm theo thứ tự
  xuất hiện của tên đầu tiên trong nhóm. Tên trùng nhau vẫn giữ đủ số lần.

Ví dụ: `group_names(["bao-cao.txt", "txt.oacob-a", "log", "gol", "Log"])` trả
`[["bao-cao.txt", "txt.oacob-a"], ["log", "gol"], ["Log"]]`.

## Tiêu chí đạt

`tests/test_group_filenames.py`:

- `test_cases`: 8 ca có biên (rỗng, một tên, tên rỗng, trùng tên, chữ hoa khác chữ thường, `"é"` dựng sẵn và `"e"` + dấu
  kết hợp cùng nhóm, thứ tự nhóm và thứ tự trong nhóm).
- `test_random_against_brute_force`: 300 danh sách ngẫu nhiên (seed cố định) so với lời giải vét cạn.
- `test_perf`: `group_names` ở n = 100.000 tên (k khoảng 12 ký tự) xong trong 10 đơn vị máy, cần O(n·k log k).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Hai tên là hoán vị của nhau khi nào? Tìm một **khoá** giống hệt nhau cho mọi hoán vị, rồi dùng `dict` từ khoá sang nhóm.

### Gợi ý 2

`dict` của Python giữ thứ tự chèn, nên thứ tự nhóm có sẵn.
