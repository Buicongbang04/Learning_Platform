---
title: "Băng thông tối thiểu để chuyển bundle kịp hạn"
level: advanced
services: []
files:
  - path: starter/solution.py
    note: Hàm min_daily_quota cần viết
  - path: tests/test_min_bandwidth.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/advanced/22-min-bandwidth -q
complexity: "O(n log S)"
perf:
  - func: min_daily_quota
    n: 50000
    units: 15
    complexity: "O(n log S)"
---

## Mục tiêu

Site air-gapped của khách nhận bản cập nhật qua một đường truyền được cấp hạn mức theo ngày. Các bundle phải tới **đúng
thứ tự** (bundle sau phụ thuộc bundle trước) và không cắt đôi một bundle qua hai ngày. IT của khách hỏi: "hạn mức mỗi ngày
tối thiểu bao nhiêu GB để xong trong D ngày?". Bài này là **binary search trên đáp án**: không tìm trong mảng, mà tìm giá
trị nhỏ nhất làm một điều kiện đơn điệu thành đúng.

## Đề bài

Viết `min_daily_quota(sizes, days)` trong `starter/solution.py`:

- `sizes`: danh sách số nguyên dương (GB), theo thứ tự phải chuyển; có thể rỗng. Phần tử ≤ 0 thì raise `ValueError`.
- `days`: số nguyên ≥ 1, không thì raise `ValueError`.
- Với hạn mức `q` GB/ngày, mỗi ngày chuyển liên tiếp các bundle kế tiếp miễn tổng trong ngày ≤ `q`; bundle không vừa phần
  còn lại của ngày thì sang ngày sau.
- Trả số nguyên `q` nhỏ nhất để chuyển hết trong **tối đa** `days` ngày. `sizes` rỗng thì trả `0`.

Ví dụ: `min_daily_quota([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5)` trả `15` (các ngày `1+2+3+4+5`, `6+7`, `8`, `9`, `10`).

## Tiêu chí đạt

`tests/test_min_bandwidth.py`:

- `test_cases`: 8 ca có biên (rỗng, một bundle, `days` lớn hơn số bundle, `days = 1`, bundle lớn nhất quyết định, bundle
  bằng nhau, đáp án không phải tổng nào có sẵn).
- `test_invalid_input`: `days = 0`, bundle 0 GB, bundle âm đều `ValueError`.
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với thử mọi hạn mức.
- `test_perf`: `min_daily_quota` ở n = 50.000 bundle (S là tổng dung lượng, cỡ 2,5·10¹⁰) xong trong 15 đơn vị máy, cần
  O(n log S).
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn (khoảng 0,06 s trên laptop 16 luồng); xem
  mục 1 của README module. Test chạy hàm trong tiến trình con và giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Viết riêng hàm `fits(q)`: chuyển tham lam với hạn mức `q` thì cần bao nhiêu ngày? Nếu `q` đủ thì mọi `q' > q` cũng đủ.

### Gợi ý 2

Đáp án nằm trong `[max(sizes), sum(sizes)]`. Tìm cạnh trái của vùng "đủ".
