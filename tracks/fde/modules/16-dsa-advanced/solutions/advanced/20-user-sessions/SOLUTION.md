# Lời giải: Dựng phiên người dùng từ log nhiều định dạng

## Hướng làm

Hai hàm parse trả `(user, ts)` hoặc `None`:

- JSON: `json.loads` trong `try`, kiểm là `dict`, `type(ts) is int` (loại `True`), `user` là chuỗi khác rỗng;
- dòng chữ: token đầu khớp đúng mẫu `\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z`, `datetime.fromisoformat` (bắt `ValueError` cho tháng
  13), cặp `key=value` vào `dict`, cần `user`.

Gom `user → list ts`, sắp từng list, một lượt cắt phiên khi khoảng cách `> gap`. O(N log N).

Lời giải: `solution.py`; lời giải bị chặn: `naive.py`.

## Số đo (máy builder, 16 luồng, `nice -n 15`, 21/12/2026)

- 1 đơn vị máy ≈ 0,07 s; giới hạn = 40 đơn vị ≈ 2,9 s (rộng có chủ ý).
- Lời giải tham chiếu ở N = 100.000 dòng: 0,19 s, tức 0,07 × giới hạn. Bản dùng `strptime` (bộ chấm tham chiếu trong test):
  0,53 s, vẫn qua.
- `naive.py` (sắp mọi sự kiện, mỗi sự kiện quét danh sách mọi phiên để tìm phiên của user, O(N × số phiên)): 0,97 s ở
  N = 10.000. Ngoại suy theo N²: ≈ 97 s, khoảng 34 × giới hạn.

## Rubric khi tự chấm (ngoài test)

| Mục | Đạt khi |
| --- | --- |
| Luật viết trước | README bài nộp liệt kê giả định cho mọi chỗ đề không nói (múi giờ, `user` có khoảng trắng) |
| Dòng hỏng | Mỗi kiểu dòng hỏng có một test riêng; không `except Exception` nuốt lỗi lập trình |
| Hiện trường | Nêu được cách báo cho khách: số dòng hỏng theo kiểu, mẫu dòng hỏng (đã che dữ liệu cá nhân) |

## Lỗi hay gặp

- `except Exception:` quanh cả vòng lặp: một lỗi lập trình biến thành "dòng hỏng" và không ai thấy.
- `isinstance(ts, int)` nhận `true`.
- Sắp toàn bộ log theo thời gian rồi mới gom: đúng nhưng thừa.
