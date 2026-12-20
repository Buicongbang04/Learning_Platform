---
title: "Vòng lặp chuyển tiếp cấu hình và điểm vào vòng"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm loop_entry cần viết
  - path: tests/test_redirect_loop.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/19-redirect-loop -q
complexity: "O(n)"
perf:
  - func: loop_entry
    n: 300000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Hệ thống cấu hình của khách cho phép một khoá "trỏ sang" khoá khác (alias). Sau nhiều lần di trú, một chuỗi alias quay
vòng và agent của bạn treo khi đọc cấu hình. Bạn cần biết **có vòng không và vòng bắt đầu ở khoá nào**, trên một agent
chỉ được vài chục KB RAM. Bài này là thuật toán Floyd (rùa và thỏ): O(n) thời gian, O(1) bộ nhớ.

## Đề bài

Viết `loop_entry(head)` trong `starter/solution.py`:

- Mỗi node có hai thuộc tính `value` (tên khoá) và `next` (node kế tiếp hoặc `None`). `head` là node đầu hoặc `None`.
- Trả **node** đầu tiên của vòng (node mà đi từ `head` gặp lần đầu và nằm trong vòng); không có vòng thì trả `None`.
- **Không sửa** chuỗi (không đổi `next`, không đổi `value`); bộ chấm kiểm cấu trúc sau khi gọi.
- **Bộ nhớ O(1):** bộ chấm đo bằng `tracemalloc` trên chuỗi 50.000 node có vòng; đỉnh cấp phát trong lời gọi phải
  ≤ 64 KiB. Tập (`set`) các node đã thăm vượt ngưỡng này.

Ví dụ: `a → b → c → d → b` trả node `b`; `a → b → None` trả `None`; một node trỏ về chính nó trả chính nó.

## Tiêu chí đạt

`tests/test_redirect_loop.py`:

- `test_cases`: 8 ca có biên (rỗng, một node không vòng, một node tự trỏ, vòng toàn chuỗi, vòng hai node, vòng ở cuối
  đuôi dài, không vòng); kiểm node trả về **và** chuỗi không bị sửa.
- `test_random_against_brute_force`: 200 chuỗi ngẫu nhiên (seed cố định) so với lời giải dùng tập.
- `test_constant_memory`: đỉnh cấp phát ≤ 64 KiB trên 50.000 node.
- `test_perf`: `loop_entry` ở n = 300.000 node xong trong 10 đơn vị máy, cần O(n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Hai con trỏ, một đi một bước, một đi hai bước. Có vòng thì chúng gặp nhau trong vòng; không vòng thì con nhanh gặp `None`.

### Gợi ý 2

Sau khi gặp nhau, đưa một con trỏ về `head` và cho cả hai đi một bước mỗi lần. Chứng minh vì sao chúng gặp nhau đúng ở
điểm vào vòng (khoảng cách từ `head` tới điểm vào bằng khoảng cách từ điểm gặp tới điểm vào, cộng bội số độ dài vòng).
