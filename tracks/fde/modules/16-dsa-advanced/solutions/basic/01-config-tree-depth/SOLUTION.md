# Lời giải: Độ sâu của cây cấu hình lồng nhau

## Hướng làm

Stack tường minh chứa `(node, độ sâu)`: lấy ra, cập nhật đáp án, đẩy các con với độ sâu + 1. Mỗi node vào và ra stack đúng
một lần: O(n) thời gian, O(n) bộ nhớ trong trường hợp xấu. BFS theo tầng cũng đúng: số tầng là độ sâu.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 12 đơn vị ≈ 0,85 s.
- Lời giải tham chiếu ở n = 200.000 node (sâu 100.001 tầng): 0,12 s, tức 0,14 × giới hạn.
- `naive.py` (dựng bảng cha rồi từ mỗi lá đi ngược lên gốc, O(n·độ sâu)): 0,11 s ở n = 4.000. Ngoại suy theo n²: ≈ 270 s,
  khoảng 320 × giới hạn.
- Đệ quy `1 + max(...)` hỏng ngay ở ca 5.000 tầng của `test_cases` (giới hạn đệ quy 1.000).

## Lỗi hay gặp

- Đệ quy: đúng trên cây nhỏ, `RecursionError` trên cây của khách.
- Đếm cạnh thay vì node (lệch một) hoặc trả 1 cho cây rỗng.
