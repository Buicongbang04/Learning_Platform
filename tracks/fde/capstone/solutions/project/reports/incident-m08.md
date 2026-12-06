---
cause: permission
evidence:
  - "SMBOSError: [Error 0] [NtStatus 0xc0000022] Unknown NtStatus error returned 'STATUS_ACCESS_DENIED'"
  - "\"updated\": [], \"deleted\": [], \"errors\": [\"finance/"
  - "Job has reached the specified backoff limit"
customer_commands:
  - kubectl -n quillo get jobs -o wide
  - kubectl -n quillo describe cronjob quillo-connector
fix: >-
  Nhờ IT (người quản file server) cấp lại quyền đọc cho tài khoản svc-quillo trên các tệp mới trong finance/ (kế thừa
  ACL của thư mục cha như các tệp cũ), rồi make connector-once: Job Complete, log JSON không còn errors, hợp đồng
  finance mới có trong GET /api/documents.
prevention: >-
  IT cấu hình ứng dụng scan/lưu tệp của phòng tài chính để tệp mới kế thừa ACL của thư mục (svc-quillo đọc được), ghi
  yêu cầu quyền đọc của svc-quillo vào tài liệu bàn giao cho IT, và cảnh báo khi connector báo errors ở hai lần chạy
  liên tiếp; giữ connector chạy tiếp các tệp khác khi một tệp lỗi như hiện nay.
---

# Báo cáo sự cố: một phần hợp đồng mới không vào quillo

## Tóm tắt

Connector đăng nhập share được, liệt kê được cây thư mục và giao được hợp đồng mới của `legal/`, nhưng không mở được
hợp đồng mới của `finance/`: Samba trả `STATUS_ACCESS_DENIED` cho từng tệp đó. Job thoát 1 (lỗi từng tệp), lặp lại ở
mọi lần chạy; tài liệu đã có không bị gỡ. quillo, quota, mạng và mật khẩu không liên quan.

## Bằng chứng (từ support bundle)

- `logs/quillo-connector-*.connector.log`: `không giao được finance/<tệp>: SMBOSError: ... STATUS_ACCESS_DENIED: ...`
  và dòng báo cáo JSON cuối có `added` là tệp `legal/`, `errors` là tệp `finance/`.
- `k8s/events.txt`: Job `BackoffLimitExceeded`, pod được tạo bình thường (không `FailedCreate`).
- Đăng nhập thành công (có `added`), nên mật khẩu đúng; lỗi chỉ ở tệp mới của một thư mục.

## Nguyên nhân

Quyền trên chính các tệp mới ở file server không cho `svc-quillo` đọc (tệp tạo bằng quy trình mới của phòng tài chính
không kế thừa ACL). Đây là `permission`: xác thực thành công, hệ thống lưu trữ từ chối quyền đọc.

## Khắc phục và kiểm lại

Xem `fix`. Kiểm lại: `make connector-once` thoát 0, `errors` rỗng, luật sư `finance` hỏi về hợp đồng mới có trích dẫn.

## Phòng ngừa

Xem `prevention`.
