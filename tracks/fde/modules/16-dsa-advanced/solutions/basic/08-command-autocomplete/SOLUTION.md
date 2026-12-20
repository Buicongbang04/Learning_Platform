# Lời giải: Gợi ý lệnh cho console vận hành

## Hướng làm

Khử trùng và sắp lệnh một lần (O(n log n)). Mỗi truy vấn: `bisect_left` tìm vị trí đầu tiên ≥ tiền tố, rồi lấy tối đa
`limit` lệnh kế tiếp còn bắt đầu bằng tiền tố (mọi lệnh cùng tiền tố nằm liền nhau). O(log n + limit) mỗi truy vấn.

Trie cũng đạt cùng bậc nếu mỗi node giữ sẵn `limit` lệnh nhỏ nhất của cây con (chèn lệnh theo thứ tự đã sắp, mỗi node giữ
`limit` lệnh đầu tiên đi qua nó).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,063 s; giới hạn = 15 đơn vị ≈ 0,95 s.
- Lời giải tham chiếu ở n = q = 100.000: 0,13 s, tức 0,13 × giới hạn.
- `naive.py` (trie, mỗi truy vấn duyệt hết cây con của tiền tố rồi sắp): đo trực tiếp ở đúng input: 54,6 s, khoảng 58 ×
  giới hạn. Quét mọi lệnh cho mỗi truy vấn (O(n·q) = 10¹⁰) còn chậm hơn.

## Lỗi hay gặp

- Không khử trùng lệnh lặp.
- So tiền tố bằng `command[:len(prefix)] == prefix` trên mọi lệnh: O(n) mỗi truy vấn.
