# Lời giải: Người leo thang chung gần nhất trong sơ đồ tổ chức

## Hướng làm

Đánh chỉ số mọi người, BFS từ gốc để có độ sâu (không đệ quy). `up[0]` là cấp trên trực tiếp (gốc trỏ về chính nó),
`up[j][v] = up[j-1][up[j-1][v]]`. Mỗi câu hỏi: đưa người sâu hơn lên cùng độ sâu bằng các bit của hiệu độ sâu; nếu chưa
trùng thì cùng nhảy từ bước lớn nhất xuống, chỉ nhảy khi hai bên chưa gặp; đáp án là cấp trên trực tiếp của điểm dừng.
O(n log n) chuẩn bị, O(log n) mỗi câu.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 20 đơn vị ≈ 1,2 s.
- Lời giải tham chiếu ở n = q = 50.000 (nhánh sâu 25.000 tầng): 0,13 s, tức 0,11 × giới hạn.
- `naive.py` (mỗi câu đi ngược lên gốc gom tổ tiên, O(q·độ sâu)): 0,06 s ở n = q = 2.000. Ngoại suy theo n² (q và độ sâu
  cùng tỉ lệ n): ≈ 38 s, khoảng 31 × giới hạn.

## Lỗi hay gặp

- Tính độ sâu bằng đệ quy: vỡ giới hạn đệ quy trên nhánh 25.000 tầng.
- Quên trường hợp một người là cấp trên của người kia (sau bước đưa lên cùng độ sâu hai bên đã trùng).
