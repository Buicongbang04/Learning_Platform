# Lời giải: token bucket với đồng hồ tiêm vào

## Hướng làm

- Trạng thái: `_tokens`, `_last` (mốc thời gian đã tính), `_lock`. Bắt đầu đầy.
- `allow`: kiểm `cost`, rồi trong khoá: đọc đồng hồ; chỉ khi `now > _last` mới nạp `(now − _last) × rate` (cắt ở
  `capacity`) và dời mốc; đủ token thì trừ và trả `True`, không thì trả `False`.
- Đồng hồ lùi: không dời mốc lùi, nên khi đồng hồ chạy lại, khoảng đã "tính" không bị cộng hai lần.

Lời giải: `token_bucket.py`.

## Vì sao khoá bao cả phần nạp

Hai luồng cùng đọc `_tokens = 1`, cùng thấy đủ, cùng trừ: cấp 2 lần cho 1 token. Với CPython có GIL, đoạn kiểm rồi trừ
không có lời gọi hàm nên gần như không bao giờ bị chen; bài test của bài không bắt được bản thiếu khoá (đã thử 30 lần × 20
luồng, chuyển luồng mỗi 1 µs: 0 lần vượt). Trên Python không GIL hay khi đồng hồ là lời gọi hệ thống chậm nằm giữa đọc và
ghi, lỗi này xuất hiện. Khoá không tốn gì đáng kể so với một lần gọi API của khách.

## Lỗi hay gặp

- Bucket bắt đầu rỗng: request đầu tiên sau khi deploy bị từ chối.
- Trừ token cả khi từ chối (bucket "nợ" token): client tự khoá mình.
- Nạp theo số lần gọi thay vì theo thời gian.
- Dùng `time.time()`: đồng hồ lùi khi NTP chỉnh, bucket nạp âm hoặc nạp quá.
