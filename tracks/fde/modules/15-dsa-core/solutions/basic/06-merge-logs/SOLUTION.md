# Lời giải: trộn log của hai node theo thời gian

## Hướng làm

Hai chỉ số `i`, `j`. Mỗi bước lấy `a[i]` khi `a[i].ts <= b[j].ts` (dấu `<=` làm dòng của `a` đứng trước khi cùng thời
điểm), ngược lại lấy `b[j]`. Một bên hết thì `extend` phần còn lại của bên kia. Không sửa đầu vào vì chỉ đọc và
`append` vào list mới.

Lời giải: `solution.py`. Thời gian O(n + m), bộ nhớ O(n + m) cho kết quả.

`sorted(a + b, key=lambda x: x[0])` cũng đúng (sort của Python ổn định) và cũng nhanh vì Timsort nhận ra hai đoạn đã sắp.
Trong phỏng vấn, người hỏi vẫn chờ bạn viết hai con trỏ và nói được vì sao `<=` chứ không phải `<`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 20/12/2026)

- 1 đơn vị máy ≈ 0,061 s; giới hạn = 10 đơn vị ≈ 0,61 s.
- Lời giải tham chiếu ở n = 200.000 dòng mỗi log: 0,06 s, tức 0,10 × giới hạn.
- `naive.py` (chèn từng dòng của `b` vào bản sao của `a` sau khi quét tuyến tính tìm vị trí, O(n·m)): 0,47 s ở
  n = 3.000. Ngoại suy theo n²: 0,47 × (200.000 / 3.000)² ≈ 2.100 s, khoảng 3.500 × giới hạn.

## Lỗi hay gặp

- Dùng `<` thay vì `<=`: dòng của `b` lên trước dòng của `a` cùng thời điểm.
- Quên nối phần còn lại khi một bên hết.
- So `datetime.fromisoformat` từng dòng: đúng nhưng chậm gấp nhiều lần so chuỗi; với ISO 8601 cùng định dạng, so chuỗi
  là đủ.
