# Lời giải: ước lượng ba điểm và Monte Carlo

## Hướng làm

- `validate`: DFS lặp (không đệ quy, để kế hoạch dài không chạm giới hạn đệ quy) theo thứ tự đầu vào, đi theo `deps`.
  Mỗi việc có ba trạng thái: chưa thăm, đang thăm, xong. Một việc được thêm vào thứ tự khi mọi phụ thuộc của nó đã xong,
  nên thứ tự ra là thứ tự topo. Gặp một việc "đang thăm" thì đoạn `path` từ việc đó tới cuối là chu trình, và vì ta đi
  theo cạnh "phụ thuộc", `cycle[i]` phụ thuộc `cycle[i+1]` đúng như định nghĩa.
- `durations`: hàm ngược CDF của phân phối tam giác, vector hoá bằng `np.where`. Trường hợp `o = p` tách riêng vì công
  thức chia cho `p - o`.
- `simulate`: lấy `u` một lần với hình dạng `(T, n)` (hàng `i` là `n` số kế tiếp của dãy, dành cho việc thứ `i`), đi theo thứ tự topo, `finish` của mỗi việc là `max` của `finish`
  các phụ thuộc cộng thời gian mẫu; tổng là `max` trên mọi việc.
- `percentiles`: `np.percentile` với phương pháp mặc định `linear`, đúng công thức trong README.
- `critical_path`: cùng lượt đi nhưng thời gian là `m`; luật hoà theo README để kết quả xác định.

Lời giải: `estimate.py`.

## Vì sao chọn phân phối tam giác, không phải PERT-beta

PERT-beta (trung bình `(o + 4m + p) / 6`) phổ biến trong sách quản lý dự án và đuôi phải mỏng hơn. Bài chọn tam giác vì
hàm ngược CDF có công thức đóng, ai cũng viết lại được bằng vài dòng ở bất kỳ ngôn ngữ nào. Bộ chấm của bài intermediate
02 và milestone m12 phải tính lại đúng số của bạn, nên quy tắc dễ viết lại quan trọng hơn hình dạng đuôi. Với cùng
`o, m, p`, tam giác cho P80 cao hơn PERT-beta một chút, tức là thận trọng hơn.

## Những điều bài cho thấy

- Ca `pilot-ngan-hang`: đường găng theo `m` dài 13 ngày, nhưng P50 là 16,08 và P80 là 17,81. Theo cùng mô phỏng, xác
  suất xong trong 13 ngày chỉ khoảng 4,5%: hai nhánh song song cùng phải xong, và mỗi việc có đuôi phải dài.
- Ca `chuoi-ba-viec` và `ba-viec-song-song` dùng cùng ba việc. P80 của chuỗi là 9,15, của song song là 4,99. Thứ tự và
  phụ thuộc quan trọng ngang ước lượng từng việc.
- Ca `thu-tu-dau-vao` là `chuoi-ba-viec` đảo thứ tự: cùng phân phối nên số gần nhau (P80 9,151 so với 9,150), nhưng không
  bằng nhau vì hàng `u` gắn với vị trí trong danh sách. Bộ chấm cần quy tắc này để tái lập từng chữ số.

## Lỗi hay gặp

- Gọi `rng.triangular`, hay gọi `rng.random(n)` cho từng việc theo thứ tự topo: ra phân phối đúng nhưng số khác quy
  tắc, mọi ca tham số hoá đều trượt. Gọi `rng.random(n)` cho từng việc theo **thứ tự đầu vào** thì ra y hệt một lời gọi
  `rng.random((T, n))`.
- Đi theo thứ tự topo khi lấy hàng `u`: đúng về thống kê nhưng sai số.
- Tính đường găng một lần theo `m` rồi chỉ mô phỏng các việc trên đường đó. Trong nhiều mẫu, nhánh khác mới là nhánh dài
  nhất; bỏ chúng là đánh giá thấp P80.
- Dùng `round` trước khi tính percentile, hoặc percentile kiểu `nearest`: lệch ở các ca `n` nhỏ.
