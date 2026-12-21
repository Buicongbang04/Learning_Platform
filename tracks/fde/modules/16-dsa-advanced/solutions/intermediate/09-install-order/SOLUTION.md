# Lời giải: Thứ tự cài gói ở site air-gapped

## Hướng làm

Kahn: đếm số phụ thuộc **khác nhau** chưa cài của mỗi gói, min-heap các gói về 0; lấy gói tên nhỏ nhất, giảm đếm của các gói
phụ thuộc nó. Heap rỗng mà còn gói: lấy một gói còn lại, đi theo một phụ thuộc còn lại tới khi gặp lại gói đã đi qua, cắt
ra chu trình. O((n + m) log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 15 đơn vị ≈ 0,90 s.
- Lời giải tham chiếu ở n = 50.000 gói, khoảng 150.000 phụ thuộc: 0,07 s, tức 0,08 × giới hạn.
- `naive.py` (mỗi bước quét mọi gói tìm gói sẵn sàng): 0,81 s ở n = 2.000. Ngoại suy theo n²: ≈ 500 s, khoảng 560 × giới
  hạn.

## Lỗi hay gặp

- Đếm phụ thuộc lặp hai lần (`["y", "y"]`): gói không bao giờ về 0.
- Báo "có vòng" bằng danh sách mọi gói còn lại: không phải chu trình, IT của khách không biết sửa ở đâu.
- Dùng `deque` thay heap: đúng thứ tự topo nhưng sai luật phá hoà.
