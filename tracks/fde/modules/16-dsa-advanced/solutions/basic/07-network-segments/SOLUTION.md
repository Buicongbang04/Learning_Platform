# Lời giải: Số phân đoạn mạng từ danh sách link

## Hướng làm

Union-find với path halving (`parent[x] = parent[parent[x]]` khi đi lên) và hợp theo kích thước. Đếm bắt đầu bằng `n`,
mỗi lần nối hai gốc khác nhau trừ 1. O((n + m) α(n)).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 10 đơn vị ≈ 0,61 s.
- Lời giải tham chiếu ở n = 200.000 thiết bị, khoảng 150.000 link: 0,05 s, tức 0,08 × giới hạn.
- `naive.py` (quick-union: không nén, không hợp theo kích thước): 0,26 s ở n = 10.000. Chuỗi link `(0, i)` (chiều ngẫu nhiên
  `(0, i)` hay `(i, 0)` mỗi link) làm cây thành chuỗi dài dần dù gắn gốc này dưới gốc kia hay ngược lại: đo cả hai cách gắn,
  ngoại suy theo n² đều khoảng 80–90 × giới hạn.

## Lỗi hay gặp

- Không kiểm chỉ số ngoài phạm vi: `IndexError` thay vì `ValueError`.
- `find` đệ quy có nén: đúng, nhưng chuỗi dài vỡ giới hạn đệ quy trước khi kịp nén.
