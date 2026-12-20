# Lời giải: vòng lặp chuyển tiếp cấu hình và điểm vào vòng

## Hướng làm

Floyd (rùa và thỏ):

1. `slow` đi 1 bước, `fast` đi 2 bước. `fast` gặp `None` thì không có vòng.
2. Gặp nhau (so bằng `is`) thì có vòng. Đặt `slow = head`, cho cả hai đi 1 bước mỗi lần; chỗ gặp lại là điểm vào.

Vì sao bước 2 đúng: gọi `a` là số bước từ `head` tới điểm vào, `L` là độ dài vòng. Khi gặp nhau, `slow` đi `a + x`,
`fast` đi `2(a + x)`, và `fast` hơn `slow` một bội số của `L`: `a + x = mL`. Từ điểm gặp, đi thêm `a` bước là
`a + x + a = mL + a`, tức đúng điểm vào; từ `head` đi `a` bước cũng tới điểm vào.

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(1), không sửa chuỗi.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,062 s; giới hạn = 10 đơn vị ≈ 0,62 s.
- Lời giải tham chiếu ở n = 300.000 (vòng vào ở giữa): 0,013 s, tức 0,02 × giới hạn. Đỉnh cấp phát trên 50.000 node: 0
  byte. Bản dùng `set` các node đã thăm: khoảng 2,6 MB, bị `test_constant_memory` chặn.
- `naive.py` (bộ nhớ O(1) nhưng với mỗi node đi lại từ `head` để xem đã gặp chưa, O(n²)): 0,08 s ở n = 3.000. Ngoại suy
  theo n²: 0,08 × 10⁴ ≈ 800 s, khoảng 1.300 × giới hạn.

## Lỗi hay gặp

- So `slow == fast` theo giá trị thay vì `is`: hai khoá cùng tên ở hai chỗ khác nhau bị coi là một.
- Đánh dấu node đã thăm bằng cách sửa `value` hay `next`: phá cấu hình của khách, bộ chấm báo "đã sửa chuỗi".
- Quên kiểm `fast.next is not None` trước khi đi hai bước.
