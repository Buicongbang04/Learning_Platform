---
title: "Khoảng trống mà không shard log nào phủ"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm coverage_gaps cần viết
  - path: tests/test_log_coverage_gaps.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/advanced/24-log-coverage-gaps -q
complexity: "O(N log N)"
perf:
  - func: coverage_gaps
    n: 100000
    units: 15
    complexity: "O(N log N)"
---

## Mục tiêu

Kiểm toán hỏi khách: "log của tháng trước có đầy đủ không?". Log nằm rải ở nhiều shard, mỗi shard báo các khoảng thời
gian nó giữ (có chồng chéo, có shard hỏng giữa chừng). Bạn cần trả lời bằng danh sách **khoảng trống** trong kỳ kiểm toán
mà không shard nào phủ. Bài này ghép gộp interval với cắt theo một khoảng cho trước, trên dữ liệu lộn xộn của nhiều nguồn.

## Đề bài

Viết `coverage_gaps(shards, lo, hi)` trong `starter/solution.py`:

- `shards`: danh sách shard; mỗi shard là danh sách cặp số nguyên `(start, end)` nửa mở `[start, end)`, **không** theo
  thứ tự, có thể chồng nhau, có thể nằm một phần hay hoàn toàn ngoài `[lo, hi)`. Shard có thể rỗng. Cặp có
  `start ≥ end` thì raise `ValueError`.
- `[lo, hi)`: kỳ kiểm toán. `lo > hi` thì raise `ValueError`; `lo == hi` thì không có khoảng trống.
- Trả danh sách khoảng trống `(start, end)` nửa mở, nằm trong `[lo, hi)`, sắp tăng, **tối đa** (hai khoảng trống không
  chạm nhau). Một điểm `t` là trống khi không cặp nào của bất kỳ shard nào có `start ≤ t < end`.
- Không sửa đầu vào.

Ví dụ: `coverage_gaps([[(0, 10), (30, 40)], [(5, 20)]], 0, 50)` trả `[(20, 30), (40, 50)]`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_log_coverage_gaps.py`:

- `test_cases`: 10 ca có biên (không shard, shard rỗng, phủ kín, trống hoàn toàn, chạm nhau không để khoảng trống, khoảng
  nằm ngoài kỳ, khoảng cắt qua `lo` và `hi`, `lo == hi`, số âm).
- `test_invalid_input`: cặp `start ≥ end` và `lo > hi` đều `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với đánh dấu từng điểm.
- `test_perf`: `coverage_gaps` ở N = n = 100.000 cặp (tổng mọi shard, 100 shard) xong trong 15 đơn vị máy, cần
  O(N log N).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Gộp mọi cặp của mọi shard thành một danh sách, sắp, quét với một biến "đã phủ tới đâu".

### Gợi ý 2

Cắt mỗi cặp về `[lo, hi)` trước khi quét (bỏ cặp rỗng sau khi cắt) thì phần biên đơn giản hơn nhiều.
