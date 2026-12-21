---
title: "Idempotency key cho API thanh toán"
level: intermediate
services: []
files:
  - path: starter/idempotency.py
    note: Lớp IdempotencyStore cần viết
  - path: tests/test_idempotency_keys.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/17-system-design-core/exercises/intermediate/01-idempotency-keys -q
---

## Mục tiêu

Mạng ở site khách chập chờn: client gửi lệnh chi, không nhận được phản hồi, gửi lại. Không có idempotency thì khách bị
chi hai lần. Bài này viết lớp lưu idempotency key phía server: cùng khoá cùng yêu cầu thì trả lại đúng phản hồi cũ, chạy
xử lý **đúng một lần** kể cả khi 20 bản gửi lại đến cùng lúc.

## Đề bài

Viết `IdempotencyStore(ttl, clock=time.monotonic)` trong `starter/idempotency.py`, với `run(key, body, handler)`:

- `ttl`: số giây giữ kết quả, số dương hữu hạn (không phải `bool`); sai thì `ValueError`. `clock()` trả thời điểm hiện tại.
- `body` là dict JSON được; hai body **giống nhau** khi `json.dumps(body, sort_keys=True)` bằng nhau (thứ tự khoá không
  quan trọng).
- Luật:
  1. Khoá chưa có (hoặc đã hết hạn): gọi `handler(body)`, lưu phản hồi, trả phản hồi. Hạn = thời điểm xong + `ttl`; hết
     hạn khi `clock() ≥ hạn`.
  2. Khoá đã có, chưa hết hạn, cùng body: trả phản hồi đã lưu, **không** gọi `handler`.
  3. Khoá đã có (đã xong hay đang chạy), body khác: raise `Conflict` (đã có sẵn, lớp con của `ValueError`).
  4. Khoá **đang chạy** ở luồng khác, cùng body: chờ nó xong rồi trả cùng phản hồi.
  5. `handler` raise: không lưu gì, ngoại lệ đi tới người gọi đó; các lời gọi đang chờ cùng khoá thử lại (một trong
     chúng chạy `handler`).
- Hai khoá **khác nhau** phải chạy `handler` song song được: không giữ một khoá chung trong lúc `handler` chạy.

## Tiêu chí đạt

`tests/test_idempotency_keys.py` (đồng hồ giả cho TTL, luồng thật cho đồng thời):

- `test_same_key_same_body_runs_once`, `test_different_keys_independent`, `test_same_key_different_body_conflicts`.
- `test_ttl_expiry_runs_again`: 29,9 s còn hạn, 30 s hết hạn.
- `test_failure_not_cached`, `test_waiters_retry_after_failure` (5 luồng, lần đầu lỗi: 1 luồng nhận lỗi, 4 luồng nhận
  phản hồi của lần thứ hai).
- `test_twenty_threads_execute_once`: 20 luồng cùng khoá, `handler` chạy đúng 1 lần, 20 phản hồi giống nhau.
- `test_concurrent_conflict_while_in_flight`, `test_different_keys_run_in_parallel` (handler hai khoá chờ nhau qua một
  `Barrier`: giữ khoá chung thì treo và test fail sau 5 s).
- `test_invalid_ttl`.

## Gợi ý

### Gợi ý 1

Mỗi khoá một bản ghi có `threading.Event`: người đến đầu tạo bản ghi (dưới khoá chung, ngắn), rồi **thả** khoá chung trước
khi chạy `handler`. Người đến sau thấy bản ghi đang chạy thì `event.wait()`.

### Gợi ý 2

Phân biệt ba trạng thái của bản ghi: đang chạy, xong thành công, xong thất bại. Thất bại thì xoá bản ghi để lần sau chạy
lại.
