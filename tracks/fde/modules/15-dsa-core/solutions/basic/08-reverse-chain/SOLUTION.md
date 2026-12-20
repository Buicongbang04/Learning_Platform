# Lời giải: đảo chuỗi bước triển khai để rollback

## Hướng làm

Ba biến `prev`, `head`, và `next` tạm. Mỗi bước: nhớ `head.next`, trỏ `head.next` về `prev`, tiến `prev = head`,
`head = next`. Python cho phép gán bộ ba trong một dòng: `head.next, prev, head = prev, head, head.next` (vế phải được
tính hết trước khi gán).

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(1), không tạo node mới, không đệ quy.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s). Thời gian đo gồm cả việc bộ chấm đi lại chuỗi đã đảo để lấy giá trị.
- Lời giải tham chiếu ở n = 500.000: 0,045 s, tức 0,09 × giới hạn.
- `naive.py` (mỗi lần đi tới cuối chuỗi, tách node cuối, nối vào chuỗi mới, O(n²)): 0,057 s ở n = 3.000. Ngoại suy theo
  n²: 0,057 × (500.000 / 3.000)² ≈ 1.600 s, khoảng 3.100 × giới hạn.

## Lỗi hay gặp

- Gán `head.next = prev` trước khi nhớ `head.next`: mất phần còn lại của chuỗi.
- Đệ quy: đẹp, nhưng `RecursionError` khi chuỗi dài hơn khoảng 1.000 node.
- Tạo node mới (`Step(value, prev)`) thay vì đảo tại chỗ: tốn gấp đôi bộ nhớ và bộ chấm báo "không dùng lại đúng các node
  cũ".
