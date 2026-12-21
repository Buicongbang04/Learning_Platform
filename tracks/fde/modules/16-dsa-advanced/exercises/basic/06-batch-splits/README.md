---
title: "Số cách chia bản ghi thành các batch"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm count_splits cần viết
  - path: tests/test_batch_splits.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/16-dsa-advanced/exercises/basic/06-batch-splits -q
complexity: "O(n·k)"
perf:
  - func: count_splits
    n: 300000
    units: 15
    complexity: "O(n·k)"
---

## Mục tiêu

Pipeline nạp dữ liệu của khách chỉ nhận batch có kích thước nằm trong một danh sách cho phép (giới hạn của API cũ). Để
ước lượng số cách lập lịch thử lại, bạn cần đếm số cách chia n bản ghi liên tiếp thành các batch hợp lệ. Bài này là quy
hoạch động một chiều (DP 1D): đáp án cho n dựng từ đáp án cho các số nhỏ hơn, tính **từ dưới lên**.

## Đề bài

Viết `count_splits(n, sizes)` trong `starter/solution.py`:

- `n ≥ 0` là số bản ghi; `sizes` là list kích thước batch cho phép (số nguyên dương, khác nhau, có thể rỗng).
- Một cách chia là một dãy kích thước (lấy từ `sizes`, được lặp lại) có tổng đúng bằng `n`; **thứ tự có nghĩa**
  (`1 + 2` khác `2 + 1`). `n = 0` có đúng một cách (không batch nào).
- Trả số cách chia, **modulo 1.000.000.007**.
- Không dùng đệ quy (kể cả đệ quy có nhớ): `n` tới 300.000 và bộ chấm đặt giới hạn đệ quy 1.000 tầng trong tiến trình con.

Ví dụ: `count_splits(4, [1, 2])` trả `5` (`1+1+1+1`, `1+1+2`, `1+2+1`, `2+1+1`, `2+2`).

## Tiêu chí đạt

`tests/test_batch_splits.py`:

- `test_cases`: 8 ca (`n = 0` có và không có kích thước, `n > 0` không có kích thước nào, ví dụ đề bài, không chia
  được, đúng một cách, ba kích thước, `n = 5.000` cần modulo và vỡ đệ quy).
- `test_random_against_brute_force`: 300 bộ nhỏ (seed cố định) so với liệt kê vét cạn.
- `test_perf`: `count_splits` ở n = 300.000 với 5 kích thước xong trong 15 đơn vị máy, cần O(n·k) với k là số kích thước.
  Test này chặn mọi cách liệt kê từng cách chia (số cách tăng theo hàm mũ).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục
  1 của README module 15. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Gọi `ways[t]` là số cách chia `t` bản ghi. Batch **cuối cùng** có kích thước `s` nào đó; phần trước nó là `t - s` bản ghi.

### Gợi ý 2

Lấy modulo ở mỗi bước, không đợi tới cuối: số nguyên Python không tràn nhưng phép cộng số khổng lồ rất chậm.
