# Lời giải: Trộn log của hàng nghìn container

## Hướng làm

Heap chứa `(ts, chỉ số luồng, vị trí)` của dòng đầu mỗi luồng không rỗng; lấy dòng nhỏ nhất ra, thay bằng dòng kế của cùng
luồng (`heapreplace`) hoặc bỏ luồng khi hết. Bộ ba tự cho luật hoà. O(N log k). `heapq.merge` với khoá tương tự cũng được.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 12 đơn vị ≈ 0,74 s.
- Lời giải tham chiếu ở N = 200.000 dòng, k = 2.000 luồng: 0,09 s, tức 0,12 × giới hạn.
- `naive.py` (mỗi bước quét đầu của mọi luồng, O(N·k)): 2,8 s ở N = 20.000 với cùng k. Ngoại suy tuyến tính theo N: ≈ 28 s,
  khoảng 38 × giới hạn.
- Gộp hết rồi `sorted` qua ở cỡ này (Timsort nhận ra các đoạn đã sắp); README nói rõ điều đó.

## Lỗi hay gặp

- Đưa `line` vào khoá so sánh: hoà theo nội dung dòng thay vì theo chỉ số luồng.
- Đẩy cả luồng vào heap một lúc: O(N log N) bộ nhớ heap.
