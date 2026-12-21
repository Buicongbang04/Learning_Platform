---
title: "Dòng cấu hình có đóng đủ ngoặc và nháy không"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm balanced cần viết
  - path: tests/test_config_quotes.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/03-config-quotes -q
complexity: "O(n)"
perf:
  - func: balanced
    n: 1000000
    units: 8
    complexity: "O(n)"
---

## Mục tiêu

Installer của bạn nhận tệp cấu hình do IT của khách sửa tay. Một dòng thiếu ngoặc hay thiếu nháy làm parser báo lỗi ở
chỗ khác hẳn, và khách gọi lúc nửa đêm. Bài này viết bộ kiểm trước khi parse: một lượt quét với stack, có thêm trạng thái
"đang trong chuỗi" và ký tự thoát.

## Đề bài

Viết `balanced(line)` trong `starter/solution.py`, trả `True` khi dòng hợp lệ theo đúng các luật sau, ngược lại `False`:

1. Ngoặc `()`, `[]`, `{}` phải đóng đúng loại và đúng thứ tự lồng nhau.
2. Nháy `'` hoặc `"` mở một chuỗi; chuỗi đóng bằng **đúng** loại nháy đã mở. Trong chuỗi, ngoặc và loại nháy kia chỉ là
   chữ thường.
3. Dấu `\` (ở trong hay ngoài chuỗi) làm ký tự **ngay sau nó** thành chữ thường. `\` ở cuối dòng (không có gì để thoát)
   là không hợp lệ.
4. Hết dòng mà chuỗi còn mở hoặc còn ngoặc chưa đóng là không hợp lệ.
5. Mọi ký tự khác, kể cả ký tự Unicode như ngoặc toàn khổ `（`, là chữ thường. Dòng rỗng hợp lệ.

Ví dụ: `url="http://x/(a"` hợp lệ (ngoặc nằm trong chuỗi); `name='it\'s'` hợp lệ; `[a, "b]"` không hợp lệ (`[` chưa
đóng); `{a: (b]}` không hợp lệ; `path=C:\` không hợp lệ.

Dòng có thể dài vài trăm nghìn ký tự (giá trị base64 nhúng trong YAML). Đừng dùng đệ quy theo độ sâu lồng.

## Tiêu chí đạt

`tests/test_config_quotes.py`:

- `test_cases`: 16 ca có biên (rỗng, chỉ chữ, ngoặc đúng và sai loại, nháy lồng loại kia, thoát trong và ngoài chuỗi,
  `\` cuối dòng, chuỗi chưa đóng, Unicode).
- `test_random_against_brute_force`: 400 dòng ngẫu nhiên (seed cố định) so với bộ kiểm tham chiếu.
- `test_perf`: `balanced` ở n = 1.000.000 ký tự (lồng sâu 500.000 tầng) xong trong 8 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Trạng thái của bộ quét gồm: stack ngoặc đang mở, loại nháy đang mở (hoặc không có), và "ký tự kế tiếp có bị thoát không".

### Gợi ý 2

Thao tác stack phải O(1): `append`/`pop` ở **cuối** list. Chèn hay xoá ở đầu list là O(n) mỗi lần.
