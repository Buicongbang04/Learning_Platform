# Lời giải: idempotency key cho API thanh toán

## Hướng làm

- Bản ghi `_Entry`: dấu vân tay body (JSON chuẩn hoá, `sort_keys`), `Event` báo xong, cờ thành công, phản hồi, hạn.
- `run` lặp: dưới khoá chung (giữ rất ngắn) dọn bản ghi đã xong mà thất bại hay hết hạn; khác dấu vân tay thì `Conflict`;
  chưa có thì tạo và nhận làm "chủ". Ngoài khoá chung: chủ chạy `handler`; người khác `wait()`, thành công thì trả phản hồi,
  thất bại thì vòng lại (một người sẽ thành chủ mới).
- `handler` lỗi: chủ xoá bản ghi, bật `Event` để người chờ tỉnh dậy, rồi raise lại.

Lời giải: `idempotency.py`.

## Ở hệ thống thật

- Kho lưu là Redis/Postgres chứ không phải dict trong một tiến trình: "tạo bản ghi nếu chưa có" là một lệnh nguyên tử
  (`SET key value NX PX ttl`, hay `INSERT … ON CONFLICT DO NOTHING`), người đến sau poll hay subscribe chờ kết quả.
- Bản ghi "đang chạy" cần hạn riêng: tiến trình chạy `handler` chết giữa chừng thì khoá không được treo mãi.
- Lưu cả mã trạng thái HTTP và body phản hồi; trả lại đúng như lần đầu (kể cả 4xx), để client không phân biệt được lần
  gửi lại.
- TTL đủ dài hơn cửa sổ retry của client (vd. 24 giờ), không thì retry muộn chạy lại.

## Lỗi hay gặp

- Kiểm "đã có chưa" rồi mới ghi, không nguyên tử: hai luồng cùng thấy chưa có, chạy hai lần.
- Giữ khoá chung suốt lúc chạy `handler`: đúng nhưng mọi yêu cầu chạy tuần tự.
- Lưu cả lỗi: lỗi tạm thời của hệ thống lõi bị "đóng băng" tới hết TTL.
- So body bằng `str(body)`: thứ tự khoá khác là "khác body".
