# Lời giải: bộ ba bút toán triệt tiêu nhau

## Hướng làm

Sắp `v = sorted(values)`. Với mỗi `i` (bỏ qua khi `v[i] == v[i-1]`, dừng khi `v[i] > 0`), hai con trỏ `lo = i + 1`,
`hi = n - 1`: tổng nhỏ hơn 0 thì tăng `lo`, lớn hơn thì giảm `hi`, bằng 0 thì ghi bộ ba rồi bỏ qua mọi giá trị trùng ở
`lo` trước khi đi tiếp. Vì `v` đã sắp và `i < lo < hi`, các bộ ra theo thứ tự tăng và tự có `a ≤ b ≤ c`.

Lời giải: `solution.py`. Thời gian O(n²), bộ nhớ O(n) cho bản sắp.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,063 s; giới hạn = 10 đơn vị ≈ 0,63 s.
- Lời giải tham chiếu ở n = 1.500: 0,054 s, tức 0,09 × giới hạn (dữ liệu đo có một nửa số âm nên vòng ngoài dừng sớm
  ở số dương đầu tiên).
- `naive.py` (ba vòng lồng, O(n³)): 0,17 s ở n = 300. Ngoại suy theo n³: 0,17 × 125 ≈ 22 s, khoảng 34 × giới hạn.

## Lỗi hay gặp

- Khử trùng bằng `set` các bộ **chỉ số** thay vì bộ **giá trị**: trả `(-1, 0, 1)` nhiều lần.
- Cho phép dùng một vị trí hai lần: `(0, 0, 0)` xuất hiện khi chỉ có hai số 0.
- Dùng bảng băm cho cặp thứ hai mà không sắp: O(n²) nhưng thứ tự kết quả và việc khử trùng phức tạp hơn nhiều.
