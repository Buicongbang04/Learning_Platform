# Lời giải: cặp hoá đơn khớp một khoản chuyển khoản

## Hướng làm

Quét `j` từ trái sang phải, giữ `first[giá trị] = vị trí đầu tiên đã thấy`. Tại `j`, nếu `target - amounts[j]` đã có
trong `first` thì cặp `(first[...], j)` là đáp án: `j` nhỏ nhất vì đây là `j` đầu tiên có cặp, `i` nhỏ nhất vì `first`
chỉ ghi lần xuất hiện đầu (`setdefault`). Kiểm **trước** khi ghi `amounts[j]` để không ghép một phần tử với chính nó.

Lời giải: `solution.py`. Thời gian O(n), bộ nhớ O(n).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,062 s; giới hạn = 10 đơn vị ≈ 0,62 s.
- Lời giải tham chiếu ở n = 200.000: 0,04 s, tức 0,065 × giới hạn (yêu cầu ≤ 0,25).
- `naive.py` (hai vòng lồng, O(n²)): 0,33 s ở n = 4.000. Ngoại suy theo n²: 0,33 × (200.000 / 4.000)² ≈ 830 s, khoảng
  1.300 × giới hạn. Dữ liệu đo đặt cặp duy nhất ở hai vị trí cuối nên vòng lồng phải quét gần hết n²/2 cặp.

## Lỗi hay gặp

- Ghi `first[amount] = j` đè lên lần đầu: với `[400, 400, 600]` trả `(1, 2)` thay vì `(0, 2)`.
- Ghi vào `dict` trước khi kiểm: `[500]` với `target = 1000` trả `(0, 0)`.
- Sắp mảng rồi dùng hai con trỏ: O(n log n) vẫn qua giới hạn, nhưng mất chỉ số gốc và thứ tự "cặp gặp đầu tiên".
