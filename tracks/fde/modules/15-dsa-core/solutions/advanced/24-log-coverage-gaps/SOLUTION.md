# Lời giải: khoảng trống mà không shard log nào phủ

## Hướng làm

1. Gộp mọi cặp của mọi shard vào một danh sách, kiểm `start < end` cho từng cặp.
2. Cắt mỗi cặp về `[lo, hi)`: `(max(start, lo), min(end, hi))`, bỏ cặp rỗng sau khi cắt.
3. Sắp, quét với `covered` = điểm xa nhất đã phủ (bắt đầu từ `lo`). Cặp bắt đầu **sau** `covered` để lại khoảng trống
   `(covered, start)`; sau đó `covered = max(covered, end)`. Cuối cùng `covered < hi` thì còn khoảng `(covered, hi)`.

Vì dùng `start > covered` (không phải `≥`), hai cặp chạm nhau không để lại khoảng trống rỗng. Khoảng trống tạo ra luôn
tối đa vì giữa hai khoảng trống liền nhau có ít nhất một cặp phủ.

Lời giải: `solution.py`. Thời gian O(N log N) với N là tổng số cặp, bộ nhớ O(N).

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Biên | Xử lý đúng `lo == hi`, cặp ngoài kỳ, cặp cắt qua `lo`/`hi`, shard rỗng |
| Tận dụng cấu trúc | Nêu được: nếu mỗi shard đã sắp sẵn, trộn k dãy bằng heap cho O(N log k) thay vì O(N log N) |
| Hiện trường | Đề xuất được cách báo cho kiểm toán: tổng thời lượng trống, khoảng trống dài nhất, shard nào hỏng vào giờ nào |

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,061 s; giới hạn = 15 đơn vị ≈ 0,91 s.
- Lời giải tham chiếu ở N = 100.000 cặp trên 100 shard: 0,08 s, tức 0,09 × giới hạn.
- `naive.py` (đi từng điểm mốc, mỗi bước quét mọi cặp để tìm cặp phủ và điểm bắt đầu kế tiếp, O(N²)): 0,55 s ở
  N = 3.000. Ngoại suy theo N²: 0,55 × (100.000 / 3.000)² ≈ 600 s, khoảng 670 × giới hạn.

## Lỗi hay gặp

- Gán `covered = end` thay vì `max`: cặp lồng bên trong làm co vùng đã phủ, sinh khoảng trống giả.
- Không cắt về `[lo, hi)`: khoảng trống tràn ra ngoài kỳ kiểm toán.
- Gộp theo từng shard rồi mới gộp chung: đúng nhưng thừa bước.
