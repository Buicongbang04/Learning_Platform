---
title: "Gộp các cửa sổ bảo trì"
level: intermediate
services: []
files:
  - path: starter/solution.py
    note: Hàm merge_windows cần viết
  - path: tests/test_merge_maintenance.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/intermediate/13-merge-maintenance -q
complexity: "O(n log n)"
perf:
  - func: merge_windows
    n: 200000
    units: 15
    complexity: "O(n log n)"
---

## Mục tiêu

Mỗi phòng ban của khách (mạng, lưu trữ, bảo mật) gửi lịch bảo trì riêng, không theo thứ tự. Bạn cần biết các khoảng thời
gian hệ thống **thực sự** bị gián đoạn để báo SLA. Bài này là gộp interval: sắp theo điểm đầu rồi quét một lượt, và chọn
đúng luật cho hai cửa sổ chạm nhau.

## Đề bài

Viết `merge_windows(windows)` trong `starter/solution.py`:

- `windows`: danh sách cặp số nguyên `(start, end)` (phút tính từ một mốc), nửa mở `[start, end)`, không theo thứ tự, có
  thể trùng nhau. `start ≥ end` là dữ liệu sai: raise `ValueError`.
- Trả danh sách cặp `(start, end)` đã gộp, sắp tăng theo `start`, các cặp rời nhau. Hai cửa sổ **chồng nhau hoặc chạm
  nhau** (`end` của cái này bằng `start` của cái kia) được gộp, vì hệ thống không kịp lên giữa hai cửa sổ liền nhau.

Ví dụ: `merge_windows([(60, 90), (0, 30), (30, 45), (80, 120)])` trả `[(0, 45), (60, 120)]`.

## Tiêu chí đạt

`tests/test_merge_maintenance.py`:

- `test_cases`: 8 ca có biên (rỗng, một cửa sổ, chạm nhau, lồng nhau, trùng hệt, rời nhau, không theo thứ tự, số âm).
- `test_invalid_window`: `start = end` và `start > end` đều `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với đánh dấu từng phút.
- `test_perf`: `merge_windows` ở n = 200.000 cửa sổ xong trong 15 đơn vị máy, cần O(n log n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Sau khi sắp theo `start`, một cửa sổ mới chỉ có thể gộp với cửa sổ **cuối cùng** trong kết quả.

### Gợi ý 2

`sorted(windows)` trả danh sách mới; `windows.sort()` sửa đầu vào của người gọi. Bộ chấm không chấm điều này,
nhưng ở hiện trường sửa dữ liệu của người gọi là loại lỗi rất khó tìm.
