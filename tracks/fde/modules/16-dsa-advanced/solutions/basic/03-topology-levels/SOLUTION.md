# Lời giải: Liệt kê thiết bị mạng theo tầng

## Hướng làm

Xử lý từng tầng như một list: ghi tên của tầng hiện tại, dựng tầng kế bằng cách nối `children` của mọi node theo thứ tự.
Mỗi node được chạm một lần: O(n). `collections.deque` với `(node, độ sâu)` cũng đúng.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s).
- Lời giải tham chiếu ở n = 500.000 node (một switch lõi nối 250.000 switch): 0,07 s, tức 0,14 × giới hạn.
- `naive.py` (hàng đợi bằng `list.pop(0)`): đo trực tiếp ở đúng input của bài: 13,7 s, khoảng 27 × giới hạn. Ở n nhỏ hơn
  (100.000) nó chỉ mất 0,4 s vì `pop(0)` là một lần `memmove` viết bằng C; cỡ đo được chọn lớn chính để lỗi này hiện ra.

## Lỗi hay gặp

- `list.pop(0)`: đúng, và nhanh tới mức không ai nghi ở cây nhỏ.
- Đệ quy theo độ sâu rồi gom theo tầng: đúng thứ tự nhưng hỏng ở cây sâu.
