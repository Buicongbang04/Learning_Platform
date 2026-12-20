# Lời giải: số kỹ sư tối thiểu cho lịch onsite

## Hướng làm

Số kỹ sư tối thiểu bằng số lịch chồng nhau nhiều nhất tại một thời điểm (mỗi lúc cần ít nhất ngần ấy người, và gán tham
lam theo giờ bắt đầu thì đủ ngần ấy). Sắp riêng các giờ bắt đầu và các giờ kết thúc. Với mỗi giờ bắt đầu theo thứ tự,
trả lại kỹ sư cho mọi lịch đã kết thúc tại hoặc trước giờ đó (`ends[j] <= start`, dấu `≤` cho phép nối đuôi), rồi cộng
một người.

Lời giải: `solution.py`. Thời gian O(n log n), bộ nhớ O(n). Cách tương đương: sắp theo giờ bắt đầu và giữ min-heap giờ
kết thúc; kích thước lớn nhất của heap là đáp án.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,060 s; giới hạn = 15 đơn vị ≈ 0,90 s.
- Lời giải tham chiếu ở n = 100.000 lịch: 0,06 s, tức 0,06 × giới hạn.
- `naive.py` (với mỗi giờ bắt đầu, đếm mọi lịch đang mở, O(n²)): 0,22 s ở n = 3.000. Ngoại suy theo n²:
  0,22 × (100.000 / 3.000)² ≈ 240 s, khoảng 270 × giới hạn.

## Lỗi hay gặp

- Coi lịch kết thúc lúc `t` và lịch bắt đầu lúc `t` là chồng nhau: thừa người.
- Sắp các sự kiện `(t, +1)` và `(t, -1)` chung một danh sách mà không đặt `-1` trước `+1` khi cùng `t`.
- Chỉ đếm số cặp lịch chồng nhau: không phải số người cần.
