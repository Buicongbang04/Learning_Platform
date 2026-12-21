# Lời giải: mock phỏng vấn 45 phút

Lời giải: `solution.py`. Mỗi câu nên đi theo năm bước: làm rõ đề, ví dụ nhỏ, vét cạn và độ phức tạp, tối ưu, tự kiểm
bằng ca biên.

## Câu 1: `top_talkers`

`Counter` đếm IP (token đầu, bỏ dòng trống) trong O(n); `heapq.nsmallest(k, ..., key=(-count, ip))` lấy `k` phần tử
trong O(u log k), u là số IP. Sắp hết `Counter` theo cùng khoá (O(u log u)) cũng qua. Câu hỏi tiếp thường gặp: log 50 GB
không vừa RAM thì sao (đếm theo từng tệp rồi gộp, hay Count-Min Sketch nếu chấp nhận xấp xỉ).

## Câu 2: `first_unique_code`

Hai lượt: đếm bằng `Counter`, rồi quét lại tìm chỉ số đầu tiên có đếm bằng 1. O(n) thời gian, O(số mã) bộ nhớ. Câu hỏi
tiếp: luồng vô hạn thì giữ `OrderedDict` các mã đang xuất hiện một lần.

## Câu 3: `has_close_pair`

Sắp, rồi chỉ cần so các phần tử **kề nhau**: nếu cặp gần nhất là `(x, z)` với `y` nằm giữa thì `|x − y| ≤ |x − z|`,
mâu thuẫn. O(n log n). Hai lần chạy cùng thời điểm (trùng giá trị) cho khoảng cách 0, nên `gap = 0` vẫn đúng. Cách O(n)
trung bình: chia thời điểm vào xô rộng `gap + 1`, chỉ so trong xô và hai xô kề.

## Rubric khi tự chấm (45 phút)

| Mục | Đạt khi |
| --- | --- |
| Làm rõ đề | Trước khi viết, hỏi lại ít nhất một điểm mơ hồ mỗi câu (hoà sắp thế nào, dòng trống, trùng thời điểm) |
| Vét cạn trước | Nói được lời giải O(n²) và độ phức tạp của nó trong dưới hai phút mỗi câu |
| Tối ưu có lý do | Nêu được vì sao lời giải tối ưu đúng (vd. vì sao chỉ cần so phần tử kề nhau) |
| Thời gian | Cả ba hàm qua test trong 45 phút, kể cả lúc tự kiểm |

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

| Hàm | n | Giới hạn | Tham chiếu / giới hạn | `naive.py` | Ước tính naive / giới hạn |
| --- | --- | --- | --- | --- | --- |
| `top_talkers` | 200.000 dòng, 20.000 IP | 10 đơn vị ≈ 0,62 s | 0,05 s, 0,08 × | `list.count` cho từng IP, O(n·u): 0,43 s ở n = 20.000 (2.000 IP), ngoại suy theo n² ≈ 43 s | ≈ 70 × |
| `first_unique_code` | 200.000 mã | 8 đơn vị (sàn 0,5 s) | 0,02 s, 0,04 × | `codes.count` cho từng mã, O(n²): 0,22 s ở n = 5.000, ngoại suy ≈ 350 s | ≈ 690 × |
| `has_close_pair` | 200.000 thời điểm | 10 đơn vị ≈ 0,62 s | 0,04 s, 0,06 × | so mọi cặp, O(n²): 0,21 s ở n = 3.000, ngoại suy ≈ 950 s | ≈ 1.500 × |
