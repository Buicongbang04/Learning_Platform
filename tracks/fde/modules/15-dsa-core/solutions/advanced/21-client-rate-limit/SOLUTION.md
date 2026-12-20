# Lời giải: phát lại rate limit cửa sổ trượt trên access log

## Hướng làm

Mỗi client một `deque` các thời điểm **đã được cho qua**. Với dòng `(t, c)`: bỏ ở đầu hàng mọi thời điểm `≤ t − window`
(đã ra khỏi `(t − window, t]`); còn ít hơn `limit` thì cho qua và `append(t)`, ngược lại ghi chỉ số vào danh sách bị
chặn. Request bị chặn không vào hàng, đúng luật "không phạt thêm".

Lời giải: `solution.py`. Thời gian O(n) khấu hao, bộ nhớ O(số client × limit).

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Đúng luật ranh giới | Nói được vì sao dùng `≤ t − window` khi bỏ, và cho ví dụ `t − window` đúng bằng một mốc cũ |
| Độ phức tạp | Giải thích được vì sao vòng `while` bên trong không làm thành O(n²) |
| Hiện trường | Nêu được ít nhất hai khác biệt giữa phát lại log và rate limit thật: đồng hồ lệch giữa các node, nhiều instance gateway (cần kho đếm dùng chung), log thiếu dòng |
| Báo cáo cho khách | Đề xuất được cách trình bày kết quả: bao nhiêu request bị chặn, của client nào, vào giờ nào, và ngưỡng `limit` nào thì không ai bị chặn |

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,064 s; giới hạn = 12 đơn vị ≈ 0,76 s.
- Lời giải tham chiếu ở n = 200.000 dòng, 20 client (một client chiếm nửa lưu lượng), `limit = 5.000`,
  `window = 25.000`: 0,04 s, tức 0,05 × giới hạn. Client nóng bị chặn khoảng 60.000 request.
- `naive.py` là biến thể "gần đúng" khó chặn nhất: mỗi request chỉ đếm lại `limit` lần cho qua gần nhất của client,
  O(n·limit). Đo trực tiếp ở đúng input của bài: 24 s, khoảng 32 × giới hạn. Biến thể đếm lại **toàn bộ** lịch sử
  (O(n × lịch sử)) còn chậm hơn nữa. `limit` và `window` của bài đo được chọn lớn chính để O(n·limit) không lọt.

## Lỗi hay gặp

- Tính cả request bị chặn vào cửa sổ: client vượt ngưỡng một lần thì bị chặn mãi.
- Cửa sổ đóng hai đầu `[t − window, t]`: lệch một giây ở ranh giới.
- Một `deque` chung cho mọi client.
