# Lời giải: Gộp sự kiện nhiều nguồn lệch đồng hồ, khử trùng theo id

## Hướng làm

Mỗi nguồn thành dãy `(ts + offset, chỉ số nguồn, vị trí, id)` (vẫn đã sắp vì offset là hằng của nguồn); `heapq.merge` trộn k
dãy theo đúng luật hoà. Khử trùng với `dict` id → thời điểm của lần **được giữ** gần nhất: bỏ khi hiệu `≤ window`, không thì
giữ và cập nhật. O(N log k) trộn, O(N) khử trùng.

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 25 đơn vị ≈ 1,75 s.
- Lời giải tham chiếu ở N = 200.000 sự kiện, 5 nguồn, `window = 3.600`: 0,22 s, tức 0,13 × giới hạn.
- `naive.py` (sắp, rồi mỗi sự kiện nhìn ngược mọi sự kiện đã giữ trong cửa sổ để tìm cùng id): 2,0 s ở N = 40.000. Số sự
  kiện trong cửa sổ tỉ lệ N nên chi phí theo N²: ≈ 51 s, khoảng 29 × giới hạn.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Độ lệch đồng hồ | Nêu được cách đo offset từ dữ liệu (cặp sự kiện chắc chắn là một, lấy trung vị) thay vì đoán |
| Cửa sổ | Giải thích vì sao mốc là lần **được giữ**, và cửa sổ là quyết định nghiệp vụ (thời gian retry của queue) |
| Báo cáo | Số sự kiện trước và sau khử trùng, offset đã dùng, cửa sổ |

## Lỗi hay gặp

- Dùng lần **gặp** gần nhất (cả lần bị bỏ) làm mốc: một chuỗi retry dày bị gộp thành một dù kéo dài hàng giờ.
- Hiệu chỉnh sau khi trộn: thứ tự sai.
