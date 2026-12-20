---
title: "Gợi ý lệnh cho console vận hành"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm suggest cần viết
  - path: tests/test_command_autocomplete.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/08-command-autocomplete -q
complexity: "O((n + q) log n + q·limit)"
perf:
  - func: suggest
    n: 100000
    units: 15
    complexity: "O((n + q) log n + q·limit)"
---

## Mục tiêu

Console vận hành mà bạn để lại cho IT của khách có ô gõ lệnh với gợi ý từ lịch sử lệnh đã chạy (hàng trăm nghìn dòng). Mỗi
phím gõ là một truy vấn tiền tố. Bài này là truy vấn tiền tố: trie, hoặc danh sách đã sắp cộng binary search.

## Đề bài

Viết `suggest(commands, queries, limit)` trong `starter/solution.py`:

- `commands`: list lệnh (chuỗi, có thể lặp; mỗi lệnh chỉ được gợi ý một lần). `queries`: list tiền tố. `limit ≥ 0`.
- Trả list cùng độ dài `queries`; phần tử thứ `i` là tối đa `limit` lệnh **bắt đầu bằng** `queries[i]`, sắp tăng theo thứ
  tự chuỗi của Python. Tiền tố rỗng khớp mọi lệnh. `limit = 0` cho list rỗng.

Ví dụ: với lịch sử `["kubectl get pods", "kubectl get svc", "kubectl logs", "kill", "ls"]`, tiền tố `"kubectl get"` cho
`["kubectl get pods", "kubectl get svc"]`.

## Tiêu chí đạt

`tests/test_command_autocomplete.py`:

- `test_cases`: 8 ca (không lệnh, không truy vấn, ví dụ đề bài, cắt theo `limit`, tiền tố rỗng, tiền tố không khớp và
  trùng cả lệnh, `limit = 0`, Unicode).
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với quét toàn bộ.
- `test_perf`: `suggest` ở n = 100.000 lệnh và 100.000 truy vấn (tiền tố dài 1–8 ký tự, `limit = 5`) xong trong 15 đơn vị
  máy, cần O((n + q) log n + q·limit). Test này chặn hai lời giải: quét mọi lệnh cho mỗi truy vấn (O(n·q)), và trie mà mỗi
  truy vấn duyệt hết cây con rồi mới sắp (tiền tố 1–2 ký tự có cây con hàng nghìn lệnh).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Trong danh sách đã sắp, mọi lệnh có cùng tiền tố nằm **liền nhau**. `bisect.bisect_left` cho vị trí đầu tiên.

### Gợi ý 2

Với trie: mỗi node giữ sẵn `limit` lệnh nhỏ nhất của cây con, dựng một lần lúc thêm lệnh theo thứ tự đã sắp.
