# Lời giải: cửa sổ log ngắn nhất có đủ các service

## Hướng làm

Hai con trỏ. `count` chỉ giữ service bắt buộc, `have` là số service bắt buộc đang có ít nhất một dòng trong cửa sổ.
Mở rộng `right`; khi `have == len(required)`, ghi nhận nếu ngắn hơn hẳn (giữ đoạn đầu khi hoà) rồi co `left` tới khi
cửa sổ thiếu một service. Mỗi chỉ số vào và ra cửa sổ một lần.

Lời giải: `solution.py`. Thời gian O(n) (cộng O(|required|) dựng bộ đếm), bộ nhớ O(|required|).

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,062 s; giới hạn = 10 đơn vị ≈ 0,62 s.
- Lời giải tham chiếu ở n = 200.000 dòng, 50 service bắt buộc: 0,016 s, tức 0,03 × giới hạn.
- `naive.py` (từ mỗi `start` quét tới khi đủ, O(n²) khi đoạn đủ rất dài hoặc không còn đủ): 0,35 s ở n = 4.000.
  Ngoại suy theo n²: 0,35 × 2.500 ≈ 870 s, khoảng 1.400 × giới hạn.

## Lỗi hay gặp

- Kiểm "đủ chưa" bằng `required <= set(cửa sổ)` mỗi bước: O(n·k), chậm khi cửa sổ dài.
- Đếm cả service không bắt buộc vào `have`.
- Trả `(start, end)` nửa mở thay vì gồm cả hai đầu như đề.
