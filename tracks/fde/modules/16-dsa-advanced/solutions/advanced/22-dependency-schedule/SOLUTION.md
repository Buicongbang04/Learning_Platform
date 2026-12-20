# Lời giải: Lịch cài đặt có phụ thuộc, giới hạn người làm và đường găng

## Hướng làm

1. Kahn (không cần phá hoà) cho một thứ tự topo và phát hiện vòng.
2. `level` tính theo thứ tự topo **ngược**: `duration + max(level của việc phụ thuộc nó)`.
3. Mô phỏng: heap sẵn sàng theo `(-level, tên)`, heap đang chạy theo `(kết thúc, tên)`. Giao việc khi còn người; nhảy tới
   thời điểm kết thúc sớm nhất; trả mọi việc kết thúc đúng lúc đó cùng lúc, đẩy việc mới sẵn sàng.
4. Đường găng: từ việc `level` lớn nhất (hoà: tên nhỏ nhất) đi theo việc phụ thuộc có `level` đúng bằng phần còn lại.

O((n + m) log n).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,075 s; giới hạn = 25 đơn vị ≈ 1,9 s.
- Lời giải tham chiếu ở n = 50.000 việc, khoảng 100.000 phụ thuộc, 8 người: 0,28 s, tức 0,15 × giới hạn.
- `naive.py` (mỗi thời điểm quét lại mọi việc tìm việc sẵn sàng và đếm người bận, O(n²)): 0,24 s ở n = 1.000. Ngoại suy theo
  n²: ≈ 610 s, khoảng 330 × giới hạn.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Đọc luật | Viết lại được luật xếp lịch thành 3 câu điều kiện trước khi viết mã |
| Đường găng | Giải thích vì sao đường găng không phụ thuộc số người, còn makespan thì có |
| Hiện trường | Nêu được việc nào nên thêm người hay làm trước để rút ngắn đợt triển khai, dựa trên đường găng |

## Lỗi hay gặp

- Giao việc trước khi trả người của các việc kết thúc cùng lúc.
- Tính `level` bằng đệ quy: vỡ giới hạn đệ quy trên chuỗi phụ thuộc dài.
