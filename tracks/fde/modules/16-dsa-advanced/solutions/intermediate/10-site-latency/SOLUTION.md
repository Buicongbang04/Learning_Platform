# Lời giải: Đường độ trễ nhỏ nhất giữa hai site

## Hướng làm

Dijkstra với `heapq`, đẩy bản ghi mới mỗi lần khoảng cách giảm, bỏ qua bản ghi cũ khi lấy ra, dừng khi lấy `dst`. Kiểm đầu
vào trước khi dựng danh sách kề. O((n + m) log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 15 đơn vị ≈ 0,90 s.
- Lời giải tham chiếu ở n = 50.000 site, khoảng 100.000 đường: 0,10 s, tức 0,11 × giới hạn.
- `naive.py` (Dijkstra chọn đỉnh gần nhất bằng quét mảng, O(n²)): 0,26 s ở n = 3.000. Ngoại suy theo n²: ≈ 72 s, khoảng 80
  × giới hạn. Bellman–Ford (O(n·m)) còn chậm hơn.

## Lỗi hay gặp

- Coi đồ thị là một chiều.
- BFS bỏ qua trọng số: sai ở ca `vi-du-de-bai`.
- Không bỏ bản ghi cũ trong heap: vẫn đúng nhưng chậm hơn nhiều trên đồ thị dày.
