# Lời giải: Đường độ trễ nhỏ nhất giữa hai site

## Hướng làm

Dijkstra với `heapq`, đẩy bản ghi mới mỗi lần khoảng cách giảm, bỏ qua bản ghi cũ khi lấy ra, dừng khi lấy `dst`. Kiểm đầu
vào trước khi dựng danh sách kề. O((n + m) log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 15 đơn vị ≈ 0,90 s.
- Dữ liệu đo: chuỗi `0 – 1 – … – (n−1)` độ trễ 1 ms và n đường ngẫu nhiên độ trễ ≥ n ms, xáo thứ tự; đường ngắn nhất đi
  hết chuỗi (50.000 bước).
- Lời giải tham chiếu ở n = 50.000 site, khoảng 100.000 đường: 0,15 s, tức 0,16 × giới hạn.
- `naive.py` (Dijkstra chọn đỉnh gần nhất bằng quét mảng, O(n²)): 0,30 s ở n = 3.000. Ngoại suy theo n²: ≈ 82 s, khoảng 86
  × giới hạn.
- Bellman–Ford có dừng sớm: quá 60 s (hơn 60 × giới hạn) ở đúng input của bài.
- SPFA (Bellman–Ford với hàng đợi): 0,76 s, tức 0,8 × giới hạn, **qua**. Trường hợp xấu của SPFA là O(n·m) nhưng dữ liệu
  này không chạm tới; README không hứa chặn nó.

## Lỗi hay gặp

- Coi đồ thị là một chiều.
- BFS bỏ qua trọng số: sai ở ca `vi-du-de-bai`.
- Không bỏ bản ghi cũ trong heap: vẫn đúng nhưng chậm hơn nhiều trên đồ thị dày.
