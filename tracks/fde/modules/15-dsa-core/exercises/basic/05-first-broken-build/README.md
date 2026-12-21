---
title: "Bản build hỏng đầu tiên, ít lần thử nhất"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm first_broken cần viết
  - path: tests/test_first_broken_build.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/05-first-broken-build -q
complexity: "O(log n)"
perf:
  - func: first_broken
    n: 1000000000
    units: 8
    complexity: "O(log n)"
---

## Mục tiêu

Khách báo "bản cài tuần này không chạy trên máy của họ, tháng trước thì chạy". Giữa hai mốc có hàng trăm bản build, và
mỗi lần thử một bản là một lần cài lại trên máy khách (vài phút, có khi phải xin cửa sổ bảo trì). Số lần thử mới là chi
phí, không phải thời gian CPU. Bài này là binary search, chấm bằng **số lần gọi**.

## Đề bài

Viết `first_broken(n, is_broken)` trong `starter/solution.py`:

- Các bản build đánh số `0 … n-1` theo thời gian, `n ≥ 0`.
- `is_broken(i)` trả `True` khi bản `i` hỏng. Đảm bảo **đơn điệu**: có một mốc `b` (`0 ≤ b ≤ n`) sao cho mọi bản `< b`
  chạy tốt và mọi bản `≥ b` hỏng. `b = n` nghĩa là không bản nào hỏng.
- Trả `b` (bản hỏng đầu tiên); không bản nào hỏng thì trả `-1`.
- Mỗi lời gọi `is_broken` được đếm. Gọi với `i` ngoài `0 … n-1` thì bộ chấm raise `IndexError`.
- **Trần số lời gọi:** với `n ≥ 1`, tối đa `⌈log₂ n⌉ + 1` lời gọi; với `n = 0`, không gọi lần nào.

Ví dụ: `n = 8`, hỏng từ bản 5: trả `5` với tối đa 4 lời gọi.

## Tiêu chí đạt

`tests/test_first_broken_build.py`:

- `test_cases`: 11 ca có biên (`n = 0`, `n = 1` hỏng và không hỏng, hỏng từ bản đầu, chỉ bản cuối hỏng, không bản nào
  hỏng, `n` là luỹ thừa của 2 và không phải); mỗi ca kiểm kết quả **và** trần số lời gọi.
- `test_random_against_brute_force`: 300 bộ `(n, b)` ngẫu nhiên (seed cố định), `n` tới 10⁶, kiểm kết quả và trần.
- `test_perf`: `first_broken` ở n = 1.000.000.000 bản xong trong 8 đơn vị máy, cần O(log n). Quét tuần tự không qua.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Giữ một khoảng `[lo, hi)` chắc chắn chứa đáp án, với quy ước `hi = n` nghĩa là "có thể không bản nào hỏng".

### Gợi ý 2

Khi khoảng chỉ còn một khả năng thì dừng, đừng gọi thêm để "xác nhận": lần gọi đó vượt trần.
