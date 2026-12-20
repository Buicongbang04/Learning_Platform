# Lời giải: tìm offset trong ring buffer đã xoay

## Hướng làm

Hai lượt binary search, mỗi lượt O(log n) lần đọc:

1. **Tìm điểm xoay** (vị trí phần tử nhỏ nhất `p`): đọc `last = ring[n - 1]` một lần; phần tử `> last` nằm ở đoạn trước
   điểm xoay, `≤ last` nằm từ điểm xoay trở đi. Tìm chỉ số đầu tiên có `ring[i] ≤ last`.
2. **Chọn đoạn**: `target ≤ last` thì đáp án (nếu có) nằm trong `[p, n - 1]`, ngược lại trong `[0, p - 1]`. Binary
   search thường trên đoạn đó.

Tổng số lần đọc ≤ 1 + ⌈log₂ n⌉ + ⌈log₂(n + 1)⌉, dưới trần `3·⌈log₂(n + 1)⌉ + 3`.

Lời giải: `solution.py`. Một lượt duy nhất (so `ring[lo]` với `ring[mid]` để biết nửa nào đã sắp) cũng qua trần nếu mỗi
vòng đọc không quá ba ô.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s). Lời giải tham chiếu ở n = 10⁸ (dãy ảo): khoảng 55 lần đọc, dưới 0,1 ms.
- `naive.py` (đọc tuần tự): 0,16 s cho 10⁶ lần đọc qua `__getitem__`. Ở n = 10⁸ với đích nằm ở vị trí n − 1: ngoại
  suy tuyến tính ≈ 16 s, khoảng 31 × giới hạn.

## Lỗi hay gặp

- So với `ring[0]` để tìm điểm xoay: sai khi mảng không xoay (`k = 0`).
- Dùng `target in ring` hay `ring.index(target)`: trông như O(1) nhưng là quét tuần tự qua `__getitem__`.
- Không xử lý `n = 0` trước khi đọc `ring[n - 1]`.
