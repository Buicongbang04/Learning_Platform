# Lời giải: Độ trễ lớn thứ k trên luồng đo

## Hướng làm

Min-heap giữ đúng k giá trị lớn nhất đã thấy: chưa đủ k thì `heappush`; đủ rồi và giá trị mới lớn hơn đỉnh thì
`heapreplace`. Đỉnh là đáp án. O(n log k) thời gian, O(k) bộ nhớ.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,06 s; giới hạn = 22 đơn vị ≈ 1,33 s.
- Lời giải tham chiếu ở n = 600.000, k = 200.000: 0,16 s, tức 0,12 × giới hạn.
- `naive.py` (list đã sắp, `bisect.insort` rồi `pop(0)`, O(n·k) nhưng là `memmove` bằng C): đo trực tiếp ở đúng input:
  20,9 s, khoảng 16 × giới hạn. Với k nhỏ (vài trăm), lời giải này nhanh ngang heap; k và n của bài được chọn lớn để nó lộ
  ra. Sắp lại sau mỗi số đo thì không bao giờ xong.

## Lỗi hay gặp

- Dùng max-heap của mọi giá trị: O(n log n) bộ nhớ và thời gian, và phải lấy ra k lần mỗi bước.
- Trả giá trị khi chưa đủ k thay vì `None`.
