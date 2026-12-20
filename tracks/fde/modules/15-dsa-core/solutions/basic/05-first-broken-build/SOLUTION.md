# Lời giải: bản build hỏng đầu tiên, ít lần thử nhất

## Hướng làm

Binary search trên khoảng nửa mở `[lo, hi)` với bất biến "đáp án `b` nằm trong `[lo, hi]`" (`b = n` là không hỏng):

- `mid = (lo + hi) // 2`; `is_broken(mid)` đúng thì `hi = mid`, sai thì `lo = mid + 1`.
- Dừng khi `lo == hi`; trả `lo` nếu `lo < n`, ngược lại `-1`. Không gọi thêm lần nào để "xác nhận".

Mỗi vòng khoảng còn một nửa, nên số lời gọi ≤ ⌈log₂(n + 1)⌉ ≤ ⌈log₂ n⌉ + 1. `mid` luôn trong `0 … n-1` vì `lo < hi ≤ n`.

Lời giải: `solution.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s). Lời giải tham chiếu ở n = 10⁹: 31 lời gọi, dưới 0,1 ms.
- `naive.py` (thử tuần tự từ bản 0): 0,165 s cho 10⁶ lời gọi. Ở n = 10⁹ (hỏng từ bản n − 3): ngoại suy tuyến tính
  ≈ 165 s, khoảng 320 × giới hạn. Ở các ca đúng sai, bản tuần tự cũng vượt trần số lời gọi ngay khi n ≥ 8.

## Lỗi hay gặp

- Khoảng đóng `[lo, hi]` với `hi = n - 1` rồi gọi thêm `is_broken(lo)` ở cuối để biết có hỏng không: dư một lời gọi,
  vượt trần khi n là luỹ thừa của 2.
- `mid = (lo + hi + 1) // 2` với `lo = mid`: vòng lặp vô hạn khi khoảng còn hai phần tử.
- Gọi `is_broken(n)` để kiểm "không hỏng": ngoài phạm vi, bộ chấm raise `IndexError`.
