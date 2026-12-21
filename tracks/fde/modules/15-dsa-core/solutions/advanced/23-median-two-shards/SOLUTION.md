# Lời giải: trung vị độ trễ của hai shard đã sắp

## Hướng làm

Viết `_kth(a, b, k)`: phần tử nhỏ thứ `k` (từ 1) của dãy gộp, với hai con trỏ đầu `i`, `j`. Mỗi vòng so
`a[i + k//2 − 1]` với `b[j + k//2 − 1]` (cắt ở cuối dãy nếu ngắn hơn); phần nhỏ hơn cùng mọi phần tử trước nó **chắc
chắn** nằm trong `k − 1` phần tử nhỏ nhất, nên loại cả đoạn đó và giảm `k`. Mỗi vòng đọc 2 ô và `k` giảm ít nhất một
nửa (trừ khi một dãy cạn). Trung vị: tổng lẻ thì `_kth(total // 2 + 1)`; tổng chẵn thì trung bình hai phần tử giữa.

Lời giải: `solution.py`. Thời gian O(log(m + n)), khoảng `4·log₂(m + n)` lần đọc cho tổng chẵn (hai lần gọi `_kth`).

Cách kinh điển khác: binary search điểm cắt `i` trên dãy ngắn hơn, `j = (m + n + 1) // 2 − i`, đúng khi
`a[i − 1] ≤ b[j]` và `b[j − 1] ≤ a[i]`. Ít lần đọc hơn (O(log min(m, n))) nhưng nhiều biên cần xử lý.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Lập luận loại phần tử | Giải thích được vì sao loại `k//2` phần tử của dãy có giá trị nhỏ hơn không bao giờ loại nhầm phần tử thứ `k` |
| Biên | Xử lý được một dãy rỗng, dãy ngắn hơn `k//2`, và `k = 1` |
| Hiện trường | Nêu được khi nào nên dùng digest xấp xỉ (t-digest, HDR histogram) thay vì trung vị chính xác trên dữ liệu thật của khách |

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- Giới hạn = 8 đơn vị (sàn 0,5 s). Lời giải tham chiếu với hai dãy ảo 10⁸ phần tử: khoảng 110 lần đọc, 0,1 ms.
- `naive.py` (đi hai con trỏ tới giữa, đọc (m + n)/2 ô): 0,54 s với hai dãy 10⁶ phần tử. Ngoại suy tuyến tính tới 10⁸:
  ≈ 54 s, khoảng 110 × giới hạn.

## Lỗi hay gặp

- Gộp rồi sắp (`sorted(list(a) + list(b))`): đọc hết cả hai dãy.
- Chia nguyên ở tổng chẵn: `(x + y) // 2` mất `.5`.
- Đọc `a[i + k//2 − 1]` khi dãy còn ít hơn `k//2` phần tử: `IndexError`.
