---
title: "Mock DSA 45 phút: ba hàm từ log của khách"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Ba hàm cần viết
  - path: tests/test_mock_dsa.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/20-fde-interview/exercises/basic/03-mock-dsa -q
complexity: "O(n log n)"
perf:
  - func: first_repeat_request
    n: 200000
    units: 8
    complexity: "O(n)"
  - func: longest_stable_window
    n: 200000
    units: 15
    complexity: "O(n)"
  - func: pair_count_within
    n: 200000
    units: 10
    complexity: "O(n log n)"
---

## Mục tiêu

Vòng coding của FDE thường là 45 phút, hai tới ba bài cỡ vừa, đề bọc trong chuyện của khách. Bài này mô phỏng đúng vòng
đó: ba hàm, mỗi hàm có lời giải vét cạn dễ thấy và lời giải tuyến tính hoặc n log n cần nghĩ thêm một bước. Bấm giờ 45 phút
(tự giác); hết giờ thì nộp những gì đã có, như vòng thật.

## Đề bài

Viết ba hàm trong `starter/solution.py`:

1. `first_repeat_request(ids)`: `ids` là list mã request theo thứ tự tới gateway. Trả mã có **lần xuất hiện thứ hai sớm
   nhất** (request bị gửi lại đầu tiên), hoặc `None` nếu không mã nào lặp. Ví dụ `["a", "b", "b", "a"]` cho `"b"`.
2. `longest_stable_window(values, tolerance)`: `values` là list số đo (độ trễ, nhiệt độ GPU...) theo thời gian. Trả độ dài
   đoạn **liên tiếp** dài nhất mà max − min ≤ `tolerance`; list rỗng cho 0. `tolerance < 0` thì raise `ValueError`. Ví dụ
   `[1, 2, 3, 10, 11]` với `tolerance = 2` cho 3.
3. `pair_count_within(latencies, limit)`: số cặp chỉ số `i < j` mà `latencies[i] + latencies[j] ≤ limit` (hai lời gọi nối
   tiếp vẫn trong ngân sách độ trễ). Ví dụ `[1, 2, 3]` với `limit = 4` cho 2.

Không sửa list đầu vào.

## Tiêu chí đạt

`tests/test_mock_dsa.py`:

- `test_first_repeat_cases`, `test_window_cases`, `test_window_negative_tolerance`, `test_pairs_cases`: các ca biên (rỗng,
  một phần tử, lặp, bằng đúng dung sai, số âm).
- `test_input_not_modified`: không sửa list đầu vào.
- `test_random_against_brute_force`: 600 ca ngẫu nhiên (seed cố định) so với vét cạn.
- `test_perf[...]`, ở n = 200.000:
  - `first_repeat_request` trong 8 đơn vị máy, cần O(n).
  - `longest_stable_window` trong 15 đơn vị máy, cần O(n). Đầu vào có đoạn ổn định dài 2.000 phần tử, nên lời giải thử mọi
    điểm đầu rồi kéo dài bị chặn.
  - `pair_count_within` trong 10 đơn vị máy, cần O(n log n).
  - Cả ba hàm, toàn bài: O(n log n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem mục 1
  của README module 15. Test chạy hàm trong tiến trình con (giới hạn đệ quy 1.000 tầng) và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Hàm 1: một set những mã đã thấy. Hàm 3: sắp xếp rồi hai con trỏ; khi cặp đầu và cuối vừa ngân sách thì mọi cặp giữa phần tử
đầu với các phần tử trước con trỏ cuối cũng vừa.

### Gợi ý 2

Hàm 2: cửa sổ trượt với hai deque đơn điệu (module 15, bài cửa sổ trượt), một giữ ứng viên min, một giữ ứng viên max. Khi
max − min vượt dung sai, dời đầu cửa sổ và bỏ phần tử đã ra khỏi cửa sổ ở đầu deque.
