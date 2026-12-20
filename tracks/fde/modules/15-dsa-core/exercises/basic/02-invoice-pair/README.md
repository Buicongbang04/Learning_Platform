---
title: "Cặp hoá đơn khớp một khoản chuyển khoản"
level: basic
services: []
files:
  - path: starter/solution.py
    note: Hàm find_pair cần viết
  - path: tests/test_invoice_pair.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/15-dsa-core/exercises/basic/02-invoice-pair -q
complexity: "O(n)"
perf:
  - func: find_pair
    n: 200000
    units: 10
    complexity: "O(n)"
---

## Mục tiêu

Kế toán của khách nhận một khoản chuyển khoản gộp và cần biết nó trả cho hai hoá đơn nào. Bài này là dạng "two sum" kinh
điển: đổi vòng lặp lồng nhau O(n²) thành một lượt quét với bảng băm, và nói được vì sao thứ tự trả về phải xác định.

## Đề bài

Viết `find_pair(amounts, target)` trong `starter/solution.py`:

- `amounts`: danh sách số nguyên (đơn vị đồng), có thể rỗng, có thể trùng, có thể âm (hoá đơn điều chỉnh giảm).
- `target`: số nguyên, số tiền của khoản chuyển khoản.
- Trả `(i, j)` với `i < j` và `amounts[i] + amounts[j] == target`; không có cặp nào thì trả `None`.
- Nhiều cặp thoả: chọn cặp có `j` nhỏ nhất; cùng `j` thì chọn `i` nhỏ nhất. Đây là cặp mà người đối soát đọc từ đầu
  sổ sẽ gặp đầu tiên.

Ví dụ: `find_pair([300, 700, 500, 500], 1000)` trả `(0, 1)`; `find_pair([500, 200, 500], 1000)` trả `(0, 2)`;
`find_pair([], 0)` trả `None`.

## Tiêu chí đạt

`tests/test_invoice_pair.py`:

- `test_cases`: 10 ca có biên (rỗng, một phần tử, cặp trùng giá trị, số âm, số 0, nhiều cặp thoả, không có cặp).
- `test_random_against_brute_force`: 300 bộ ngẫu nhiên (seed cố định) so với lời giải vét cạn.
- `test_perf`: `find_pair` ở n = 200.000 xong trong 10 đơn vị máy, cần O(n), và trả đúng cặp. Test này chặn lời giải
  O(n²) (hai vòng lồng); nó không phân biệt được O(n) với O(n log n), nên sắp rồi dùng hai con trỏ vẫn có thể qua. Lời
  giải O(n) mà hằng số nặng hơn nhiều lần (vd. dựng `dict` hay list mới ở mỗi bước) vẫn có thể trượt.
- Một **đơn vị máy** là thời gian `fdedsa.calibrate()` đo ngay trên máy bạn khi chạy test (khoảng 0,06 s trên laptop 16
  luồng), nên giới hạn tự co giãn theo máy; xem mục 1 của README module. Test chạy hàm của bạn trong tiến trình con và
  giết nó khi quá hạn.

## Gợi ý

### Gợi ý 1

Với mỗi `j`, câu hỏi là "đã thấy `target - amounts[j]` ở vị trí nào trước `j` chưa?". Cấu trúc nào trả lời câu đó O(1)?

### Gợi ý 2

Khi một giá trị xuất hiện nhiều lần, bạn cần nhớ vị trí nào của nó để ra `i` nhỏ nhất?
