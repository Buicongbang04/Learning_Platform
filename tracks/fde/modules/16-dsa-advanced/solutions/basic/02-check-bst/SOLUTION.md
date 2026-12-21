# Lời giải: Kiểm chỉ mục phiên bản có đúng là cây tìm kiếm

## Hướng làm

Stack chứa `(node, cận dưới, cận trên)`, ban đầu `(gốc, None, None)`. Node vi phạm khoảng thì trả `False`; con trái nhận
`(cận dưới, key)`, con phải nhận `(key, cận trên)`. Khoảng mở hai đầu vì không cho khoá trùng. O(n) thời gian.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,065 s; giới hạn = 10 đơn vị ≈ 0,65 s.
- Lời giải tham chiếu ở n = 200.000 node (lệch, sâu 100.000 tầng): 0,06 s, tức 0,09 × giới hạn.
- `naive.py` (với mỗi node gom mọi khoá của hai cây con rồi so, O(n²) trên cây lệch): 0,49 s ở n = 4.000. Ngoại suy theo
  n²: ≈ 1.200 s, khoảng 1.900 × giới hạn.

## Lỗi hay gặp

- Chỉ so với con trực tiếp (ca `chau-vi-pham-to-tien`).
- Dùng `≤` thay vì `<`: cho khoá trùng lọt qua.
- Đệ quy trên cây lệch sâu 3.000 tầng của `test_cases`.
