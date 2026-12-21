# Lời giải: khử trùng danh sách hostname, giữ thứ tự

## Hướng làm

Một `set` các khoá đã gặp và một list kết quả. Với mỗi tên: `strip()`, bỏ tên rỗng, tính khoá
`name.rstrip(".").lower()`, chỉ thêm khi khoá chưa có trong `set`. Kết quả giữ tên đã strip của lần đầu.

Lời giải: `solution.py`. Thời gian O(n) trung bình (cộng độ dài tên), bộ nhớ O(n).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,061 s; giới hạn = 10 đơn vị ≈ 0,61 s.
- Lời giải tham chiếu ở n = 200.000: 0,05 s, tức 0,08 × giới hạn.
- `naive.py` (khoá giữ trong list, `in` O(n)): 1,34 s ở n = 20.000. Ngoại suy theo n²: 1,34 × 100 ≈ 134 s, khoảng
  220 × giới hạn.

## Lỗi hay gặp

- So tên gốc thay vì khoá: `WEB01` và `web01.` thành hai máy, installer cài agent hai lần.
- Trả khoá (chữ thường) thay vì tên gốc của lần đầu: mất cách viết mà IT của khách dùng.
- `dict.fromkeys(names)`: giữ thứ tự nhưng không chuẩn hoá khoá.
