---
inputs:
  daily_users: 5000000
  writes_per_user: 8
  reads_per_user: 12
  peak_factor: 4
  bytes_per_write: 600
  bytes_per_read: 3000
  retention_days: 90
  replication: 3
estimates:
  write_qps: 462.963
  read_qps: 694.444
  peak_qps: 4629.63
  storage_bytes: 6480000000000
  peak_egress_bps: 66666667
requirements:
  functional:
    - Tạo thông báo từ hệ thống giao dịch, OTP và marketing qua một API nội bộ
    - Đẩy thông báo qua push, gửi SMS dự phòng cho OTP khi push không tới trong 30 giây
    - Hộp thư trong app xem lại thông báo 90 ngày, đánh dấu đã đọc
  non_functional:
    - OTP tới máy người dùng dưới 5 giây ở p95
    - Không mất thông báo giao dịch khi một thành phần hỏng
    - Dữ liệu thông báo nằm trong trung tâm dữ liệu của ngân hàng
components:
  - {name: notify-api, role: Nhận yêu cầu tạo thông báo, ghi vào outbox cùng idempotency key}
  - {name: queue, role: Hàng đợi bền chia theo loại (OTP, giao dịch, marketing)}
  - {name: dispatcher, role: Worker đọc hàng đợi, gọi push gateway hay SMS gateway, ghi kết quả}
  - {name: inbox-db, role: Postgres chia partition theo tháng giữ hộp thư 90 ngày}
  - {name: rate-limiter, role: Token bucket dùng chung giữ dưới hạn mức của push và SMS}
bottlenecks:
  - {component: dispatcher, risk: Đỉnh lương ngày 25 gấp 4 lần trung bình, mitigation: Hàng đợi hấp thụ đỉnh và tăng số worker theo độ dài hàng đợi}
  - {component: rate-limiter, risk: Push gateway của nhà cung cấp chỉ nhận 2.000 tin mỗi giây, mitigation: Ưu tiên OTP và giao dịch, dồn marketing sang giờ thấp điểm}
  - {component: inbox-db, risk: Bảng hộp thư 6,5 TB làm index và vacuum chậm, mitigation: Partition theo tháng và drop partition quá 90 ngày}
---

# Thiết kế: hệ thống thông báo cho app ngân hàng

```mermaid
flowchart LR
    core[Hệ thống giao dịch] --> api[notify-api] --> q[queue] --> d[dispatcher]
    d --> rl[rate-limiter]
    d --> push[Push gateway]
    d --> sms[SMS gateway]
    d --> db[(inbox-db)]
```

Gửi lại không trùng: notify-api ghi thông báo vào outbox trong cùng giao dịch với sự kiện gốc, kèm mã giao dịch làm
idempotency key. Dispatcher chỉ đánh dấu đã gửi khi gateway xác nhận; gửi lại sau timeout dùng lại đúng mã đó, nên điện
thoại và hộp thư bỏ bản trùng.

Cao điểm: khoảng 4.630 request/giây vào lúc lương về ngày 25, gấp 4 lần mức trung bình 1.157. Hàng đợi bền queue giữ phần vượt,
dispatcher tự tăng từ 4 lên 16 worker khi hàng đợi dài quá 50.000 tin.

Hạn mức nhà cung cấp: push gateway nhận tối đa 2.000 tin/giây, SMS 200 tin/giây. Token bucket rate-limiter dùng chung giữ dưới hai mức
đó; khi chạm trần, OTP và tin giao dịch đi trước, marketing chờ tới sau 22 giờ.

Lưu trữ: 90 ngày hộp thư với 3 bản sao là khoảng 6,5 TB. Bảng inbox-db chia partition theo tháng; mỗi đêm job dọn drop nguyên
partition cũ hơn 90 ngày thay vì xoá từng dòng.

Khi push gateway sập: thông báo nằm lại trong hàng đợi, OTP chuyển sang SMS sau 30 giây. Người dùng nhận OTP chậm hơn
nhưng không mất, tin giao dịch vẫn hiện trong hộp thư khi họ mở app.

Đánh đổi: chọn outbox trong Postgres của ngân hàng thay vì Kafka. Đội vận hành của ngân hàng đã quen Postgres và chưa có
người trực Kafka; 4.630 request/giây vẫn nằm trong sức của một cụm Postgres, đổi lại phải chuyển sang Kafka nếu lưu lượng
tăng gấp mười.
