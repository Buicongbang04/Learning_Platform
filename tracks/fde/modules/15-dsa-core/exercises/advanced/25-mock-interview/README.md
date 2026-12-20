---
title: "Mock phỏng vấn 45 phút: ba câu trên log của khách"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Ba hàm top_talkers, first_unique_code, has_close_pair cần viết
  - path: tests/test_mock_interview.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/advanced/25-mock-interview -q
complexity: "O(n log n)"
perf:
  - func: top_talkers
    n: 200000
    units: 10
    complexity: "O(n log n)"
  - func: first_unique_code
    n: 200000
    units: 8
    complexity: "O(n)"
  - func: has_close_pair
    n: 200000
    units: 10
    complexity: "O(n log n)"
---

## Mục tiêu

Vòng DSA của FDE thường là 45 phút, hai tới ba câu ngắn bọc trong ngữ cảnh khách hàng. Bài này mô phỏng đúng như vậy:
**hẹn giờ 45 phút**, đọc đề, nói to cách làm (như đang nói với người phỏng vấn), viết cả ba hàm, rồi mới chạy test. Thời
gian dựa trên tự giác; bộ chấm chỉ chấm đúng sai và độ phức tạp.

## Đề bài

Viết ba hàm trong `starter/solution.py`. Không sửa đầu vào ở cả ba hàm.

**1. `top_talkers(lines, k)`.** Khách báo băng thông tăng vọt. `lines` là các dòng access log; địa chỉ IP là **token đầu
tiên** của dòng (tách theo khoảng trắng). Dòng rỗng hay chỉ có khoảng trắng bị bỏ. Trả `k` cặp `(ip, số dòng)` nhiều dòng
nhất, sắp theo số dòng giảm dần, hoà thì theo `ip` tăng dần (so chuỗi). Ít hơn `k` IP thì trả hết; `k ≤ 0` thì trả `[]`.
Ví dụ: `top_talkers(["10.0.0.2 GET /", "10.0.0.1 GET /a", "10.0.0.2 POST /b"], 1)` trả `[("10.0.0.2", 2)]`.

**2. `first_unique_code(codes)`.** Trong danh sách mã lỗi (chuỗi) theo thời gian, mã nào **chỉ xuất hiện đúng một lần**
thường là lỗi hiếm cần xem tay. Trả **chỉ số** của mã như vậy xuất hiện sớm nhất; không có thì `-1`. Phân biệt hoa thường.
Ví dụ: `first_unique_code(["E42", "E17", "E42", "E99"])` trả `1`.

**3. `has_close_pair(timestamps, gap)`.** `timestamps` là thời điểm (giây, số nguyên, **không theo thứ tự**, có thể trùng)
của các lần một job cron chạy. Trả `True` khi có **hai lần chạy khác nhau** (hai vị trí khác nhau trong danh sách) cách
nhau `≤ gap` giây; ngược lại `False`. `gap < 0` thì raise `ValueError`. Ví dụ: `has_close_pair([300, 0, 125], 120)` trả
`False`; với `gap = 175` trả `True`.

Bài advanced này **có test** (khác quy ước "advanced chỉ có SOLUTION.md" của module khác) vì đề thuật toán chấm được.

## Tiêu chí đạt

`tests/test_mock_interview.py`:

- Mỗi hàm có `test_<hàm>_cases` (biên: rỗng, một phần tử, trùng, hoà, Unicode khi là chuỗi) và
  `test_<hàm>_random_against_brute_force` (seed cố định, so với vét cạn). `test_has_close_pair_negative_gap`: `gap < 0`
  là `ValueError`.
- `test_perf[top_talkers]`: `top_talkers` ở n = 200.000 dòng (20.000 IP) xong trong 10 đơn vị máy, cần O(n log n).
- `test_perf[first_unique_code]`: `first_unique_code` ở n = 200.000 mã xong trong 8 đơn vị máy, cần O(n).
- `test_perf[has_close_pair]`: `has_close_pair` ở n = 200.000 thời điểm xong trong 10 đơn vị máy, cần O(n log n).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Cả ba câu đều có lời giải vét cạn O(n²) viết trong hai phút. Nói nó ra trước, nêu độ phức tạp, rồi mới tối ưu: đó là điều
người phỏng vấn muốn nghe.

### Gợi ý 2

Câu 1 và 2 cần một lượt đếm. Câu 3: sau khi sắp, cặp gần nhau nhất luôn là hai phần tử **kề nhau**.
