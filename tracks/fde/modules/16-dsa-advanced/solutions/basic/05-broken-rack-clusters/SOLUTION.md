# Lời giải: Đếm cụm node hỏng trên sơ đồ rack

## Hướng làm

Duyệt mọi ô; gặp `#` chưa thăm thì tăng bộ đếm và lan bằng stack, đánh dấu ngay khi **đẩy** (không phải khi lấy ra) để mỗi
ô vào stack tối đa một lần. O(rows × cols).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 12 đơn vị ≈ 0,74 s.
- Lời giải tham chiếu ở n = 360.000 ô (lưới 600 × 600, một cụm hình rắn): 0,09 s, tức 0,12 × giới hạn.
- `naive.py` (lan nhãn nhỏ nhất qua cả lưới, lặp tới khi ổn định): 5,8 s ở lưới 100 × 100. Số lượt lặp tăng theo chiều dài
  cụm rắn nên chi phí tăng ít nhất theo n^1,5: ngoại suy ≥ 1.200 s, hơn 1.600 × giới hạn.
- DFS đệ quy hỏng ở ca `ran-sau` (cụm dài hơn 1.000 ô).

## Lỗi hay gặp

- Đánh dấu khi lấy ra khỏi stack: một ô bị đẩy nhiều lần, chậm gấp vài lần.
- Coi ô chéo là kề nhau.
