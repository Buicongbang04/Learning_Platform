# Lời giải: gộp các cửa sổ bảo trì

## Hướng làm

`sorted(windows)` (không sửa đầu vào), rồi quét: cửa sổ mới có `start ≤ end` của cửa sổ cuối trong kết quả thì gộp
(dấu `≤` gộp cả hai cửa sổ chạm nhau), ngược lại thêm mới. Kiểm `start < end` cho từng cửa sổ trong lúc quét.

Lời giải: `solution.py`. Thời gian O(n log n) do bước sắp, bộ nhớ O(n).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,064 s; giới hạn = 15 đơn vị ≈ 0,96 s.
- Lời giải tham chiếu ở n = 200.000 cửa sổ xáo trộn: 0,13 s, tức 0,13 × giới hạn.
- `naive.py` (mỗi cửa sổ quét cả danh sách đã gộp để tìm chỗ chồng, O(n²) khi các cửa sổ rời nhau): 0,14 s ở n = 3.000.
  Ngoại suy theo n²: 0,14 × (200.000 / 3.000)² ≈ 640 s, khoảng 660 × giới hạn.

## Lỗi hay gặp

- Dùng `<` thay vì `≤`: hai cửa sổ `[0, 30)` và `[30, 45)` thành hai khoảng gián đoạn, báo SLA sai.
- Gán `end` của cửa sổ mới cho kết quả thay vì `max`: cửa sổ lồng bên trong làm co cửa sổ ngoài.
- `windows.sort()` tại chỗ: đổi thứ tự dữ liệu của người gọi.
