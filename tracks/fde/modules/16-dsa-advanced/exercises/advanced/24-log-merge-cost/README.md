---
title: "Chi phí nhỏ nhất để gộp các tệp log liền kề"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm merge_cost cần viết
  - path: tests/test_log_merge_cost.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/advanced/24-log-merge-cost -q
complexity: "O(n³)"
perf:
  - func: merge_cost
    n: 200
    units: 25
    complexity: "O(n³)"
---

## Mục tiêu

Hệ thống lưu trữ của khách chỉ cho phép gộp hai tệp log **liền kề theo thời gian** mỗi lần (để giữ thứ tự), và mỗi lần gộp
phải đọc rồi ghi lại toàn bộ hai tệp: chi phí I/O bằng tổng kích thước. Gộp 200 tệp của một tháng thành một theo thứ tự nào
thì tốn ít I/O nhất? Bài này là quy hoạch động trên đoạn (interval DP): đáp án của một đoạn dựng từ hai đoạn con.

## Đề bài

Viết `merge_cost(sizes)` trong `starter/solution.py`:

- `sizes`: list kích thước tệp (MB, số nguyên dương, ≤ 0 thì `ValueError`) theo thứ tự thời gian.
- Mỗi bước gộp hai tệp **kề nhau** thành một tệp đứng đúng chỗ của chúng, kích thước bằng tổng, chi phí bằng tổng đó.
- Trả tổng chi phí nhỏ nhất để còn một tệp. Không có hay chỉ có một tệp thì trả `0`.

Ví dụ: `[40, 10, 30, 20]` trả `200`, vd. `40 + 10 = 50`, `30 + 20 = 50`, rồi `50 + 50 = 100`. Với `[3, 2, 2, 3]`,
gộp cặp kề nhỏ nhất trước (`2 + 2`) cho tổng 21, còn `3 + 2`, `2 + 3`, rồi `5 + 5` cho 20: tham lam không đủ.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_log_merge_cost.py`:

- `test_cases`: 6 ca (rỗng, một tệp, hai tệp, ví dụ đề bài, gộp nhỏ trước, tham lam gộp cặp nhỏ nhất chưa chắc tối ưu);
  `test_invalid_size`.
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với thử mọi cách chia.
- `test_perf`: `merge_cost` ở n = 200 tệp xong trong 25 đơn vị máy, cần O(n³) (tối ưu Knuth cho O(n²) cũng qua). Test này
  chặn mọi cách thử các thứ tự gộp mà không nhớ kết quả đoạn con (số thứ tự tăng theo số Catalan).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng, đủ cho đệ quy có nhớ sâu 200) và
  giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Lần gộp **cuối cùng** của đoạn `[i, j]` ghép một tệp từ `[i, k]` với một tệp từ `[k + 1, j]`, chi phí bằng tổng cả đoạn
(prefix sum). Tính các đoạn theo độ dài tăng dần.
