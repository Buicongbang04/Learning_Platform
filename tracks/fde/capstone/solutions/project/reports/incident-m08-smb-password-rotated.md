---
cause: credentials
evidence:
  - "đồng bộ thất bại: LogonFailure: Received unexpected status from the server: The attempted logon is invalid."
  - "STATUS_LOGON_FAILURE: 0xc000006d"
  - "Job has reached the specified backoff limit"
customer_commands:
  - kubectl -n quillo describe cronjob quillo-connector
  - kubectl -n quillo get jobs -o wide
  - kubectl -n quillo get events --field-selector type=Warning
fix: >-
  IT xác nhận đã xoay mật khẩu tài khoản dịch vụ svc-quillo theo chính sách hết hạn mật khẩu. FDE ghi mật khẩu mới vào
  tệp smb-password trong thư mục secret ngoài repo (0600), chạy lại make deploy SITE=lawfirm-prod SECRETS_DIR=... để
  cập nhật Secret quillo-connector-smb, rồi make connector-once: Job Complete, hợp đồng mới vào quillo trong vài phút.
prevention: >-
  Đưa svc-quillo vào danh sách tài khoản dịch vụ được thông báo trước khi xoay mật khẩu (hoặc loại khỏi chính sách hết
  hạn, dùng mật khẩu dài do IT quản lý), ghi bước cập nhật Secret vào runbook, và thêm cảnh báo khi Job connector thất
  bại hai lần liên tiếp thay vì chờ luật sư phát hiện thiếu hợp đồng.
---

# Báo cáo sự cố: hợp đồng mới trên share không vào quillo

## Tóm tắt

Từ chiều qua mọi lần chạy connector (CronJob `quillo-connector`, 15 phút một lần) đều thất bại ngay ở bước đăng nhập
file share: Samba trả `STATUS_LOGON_FAILURE` cho tài khoản `svc-quillo`. Connector không giao được tệp nào, nên hợp
đồng mới trên share không tới inbox của worker; tài liệu cũ vẫn trong database nên hỏi đáp về hợp đồng cũ bình thường.
quillo, Keycloak, quota và mạng không liên quan.

## Bằng chứng (từ support bundle)

- `logs/quillo-connector-<job>-<pod>.connector.log`: `đồng bộ thất bại: LogonFailure: ... The attempted logon is
  invalid ... STATUS_LOGON_FAILURE: 0xc000006d`. Lỗi cả phiên (thoát 2), không phải lỗi từng tệp.
- `k8s/events.txt`: Job connector `BackoffLimitExceeded`; không có `FailedCreate`, không có lỗi mount Secret: pod được
  tạo, chạy và tự thoát.
- `k8s/describe-cronjobs.txt`: mật khẩu đọc từ Secret `quillo-connector-smb` (bundle chỉ có tên Secret, không có giá
  trị); Secret không đổi kể từ lần deploy cuối, trong khi IT báo có bảo trì trong tuần.
- `logs/it-backup-agent-*`, quota và các pod khác bình thường; `quillo/healthz.txt` trả `200` với `db`, `llm`, `embed`.

## Nguyên nhân

Mật khẩu của `svc-quillo` ở phía file server đã đổi (xoay định kỳ), Secret trong namespace vẫn giữ mật khẩu cũ. Đây là
`credentials`: thông tin xác thực sai/hết hạn, không phải lỗi cấu hình của connector (cùng cấu hình đã chạy đúng tới
chiều qua) và không phải quyền (đăng nhập thất bại trước khi tới bước đọc tệp).

## Khắc phục và kiểm lại

Xem `fix`. Kiểm lại: `make connector-once` thoát 0, log JSON có `added` là các hợp đồng mới; `GET /api/documents`
(token quản trị) có các tệp đó; một luật sư `legal` hỏi về hợp đồng mới có trích dẫn.

## Phòng ngừa

Xem `prevention`.
