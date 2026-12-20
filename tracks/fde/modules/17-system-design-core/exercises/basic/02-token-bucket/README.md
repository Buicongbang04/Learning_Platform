---
title: "Token bucket với đồng hồ tiêm vào"
level: basic
services: []
files:
  - path: starter/token_bucket.py
    note: Lớp TokenBucket cần viết
  - path: tests/test_token_bucket.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/basic/02-token-bucket -q
---

## Mục tiêu

API của sản phẩm chạy ở site khách gọi về hệ thống lõi của khách (ERP, core banking), và IT của khách đặt hạn mức: tối đa
50 request/giây, cho phép dồn tối đa 200. Vượt là bị khoá API key. Bài này viết token bucket phía client để không bao giờ
vượt, với **đồng hồ tiêm vào** để test được mà không phải ngủ.

## Đề bài

Viết lớp `TokenBucket(capacity, rate, clock=time.monotonic)` trong `starter/token_bucket.py`:

- `capacity` (> 0) là số token tối đa; `rate` (≥ 0) là số token nạp thêm mỗi giây; `clock()` trả thời điểm hiện tại
  (giây, số thực). Tham số là số hữu hạn, không phải `bool`; sai thì `ValueError`.
- Bucket bắt đầu **đầy**. Token nạp **liên tục** theo thời gian thực đã trôi kể từ lần tính trước: thêm
  `(now − last) × rate`, không vượt `capacity`.
- `allow(cost=1)`: nếu đang có ≥ `cost` token thì trừ `cost` và trả `True`; ngược lại trả `False` và **không** trừ gì.
  `cost` phải > 0 và ≤ `capacity`, sai thì `ValueError`.
- Đồng hồ có thể **lùi** (đồng hồ hệ thống bị chỉnh, đổi máy ảo): khi `now` nhỏ hơn mốc đã tính thì không nạp gì và giữ
  mốc cũ; nạp lại khi đồng hồ vượt qua mốc cũ.
- **An toàn khi nhiều luồng** gọi `allow` cùng lúc: tổng số lần được cấp không bao giờ vượt số token có.

## Tiêu chí đạt

`tests/test_token_bucket.py` (đồng hồ giả, không ngủ):

- `test_starts_full_then_rejects`, `test_refill_over_time`, `test_refill_capped_at_capacity`, `test_fractional_refill`.
- `test_cost_and_failed_attempt_keeps_tokens`: lần bị từ chối không trừ token.
- `test_clock_going_backwards`, `test_rate_zero_never_refills`, `test_default_clock`.
- `test_invalid_arguments`: 7 dạng tham số sai là `ValueError`.
- `test_threads_never_exceed_capacity`: 20 luồng × 200 lần trên bucket 100 token, đồng hồ đứng yên: tổng cấp đúng 100.

**Giới hạn của bộ chấm:** với CPython có GIL, đoạn "kiểm rồi trừ" ngắn không chứa lời gọi hàm gần như không bao giờ bị
chen giữa, nên test nhiều luồng ở trên **không** bắt được một bản thiếu khoá. Bản đó vẫn sai: trên Python không GIL
(3.13t), hay khi phần nạp gọi đồng hồ hệ thống giữa lúc đọc và ghi, hai luồng cùng thấy còn 1 token. Dùng
`threading.Lock` bao cả phần nạp lẫn phần trừ.

## Gợi ý

### Gợi ý 1

Không cần luồng nền nạp token: tính số token lười (lazy) mỗi khi `allow` được gọi, từ thời gian đã trôi.

### Gợi ý 2

Bucket một token/giây với `capacity = 1` khác bucket `capacity = 60` ở chỗ nào khi khách gửi 60 request dồn trong một
giây sau một phút im lặng?
