# Lời giải: Top k mã lỗi trên toàn bộ site

## Hướng làm

`Counter` cộng theo mã (O(n)), rồi `heapq.nsmallest(k, items, key=lambda x: (-tổng, mã))` giữ heap kích thước k
(O(u log k)). Khoá `(-tổng, mã)` gói cả hai luật sắp vào một phép so.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 10 đơn vị ≈ 0,61 s.
- Lời giải tham chiếu ở n = 300.000 dòng (khoảng 200.000 mã, k = 2.000): 0,10 s, tức 0,17 × giới hạn.
- `naive.py` (chọn phần tử tốt nhất k lần, O(u·k)): đo trực tiếp ở đúng input: 27,8 s, khoảng 46 × giới hạn.
- Sắp toàn bộ (O(u log u)) chạy khoảng 0,2 s ở cỡ này và **qua**: README nói rõ test không phân biệt hai cách đó.

## Lỗi hay gặp

- Quên cộng các dòng cùng mã từ nhiều site.
- Sắp theo `(-tổng, mã)` nhưng `k ≤ 0` vẫn trả phần tử.
