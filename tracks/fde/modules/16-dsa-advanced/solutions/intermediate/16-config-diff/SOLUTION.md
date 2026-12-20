# Lời giải: Diff hai tệp cấu hình với ít thay đổi nhất

## Hướng làm

Bảng `L[i][j]` = độ dài LCS của `old[i:]` và `new[j:]`, tính từ góc dưới phải. Đi từ `(0, 0)`: dòng bằng nhau thì giữ (đi
chéo); không thì đi về phía `L` lớn hơn, ghi `-` (bỏ dòng của `old`) hoặc `+`. Hết một bên thì xả bên kia. O(n·m) thời gian
và bộ nhớ.

Tệp thật thường giống nhau gần hết: cắt phần đầu và cuối trùng trước khi dựng bảng giảm mạnh n, m. Thuật toán Myers
(O((n + m)·D), D là số thay đổi) là thứ `git diff` dùng.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 25 đơn vị ≈ 1,7 s.
- Lời giải tham chiếu ở n = m = 1.200: 0,16 s, tức 0,09 × giới hạn.
- `naive.py` (thử mọi cách, không nhớ, bằng stack): 0,44 s ở n = m = 16 và tăng theo hàm mũ; ở 1.200 dòng không bao giờ xong.
- Biến thể "mỗi ô của bảng lưu cả dãy chung" (O(n·m·L)) **không** bị chặn trên dữ liệu này: khi dòng ít trùng, Python chia
  sẻ tuple thay vì chép và nó chạy nhanh ngang tham chiếu. Bộ chấm không hứa chặn nó.

## Lỗi hay gặp

- Dùng `difflib`: không bảo đảm số dòng giữ lớn nhất.
- Đi ngược bảng sai hướng khi hoà rồi lệch dòng giữa `old` và `new`.
