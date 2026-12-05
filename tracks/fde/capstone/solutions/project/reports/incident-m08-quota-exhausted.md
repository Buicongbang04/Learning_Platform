---
cause: resource-limit
evidence:
  - "is forbidden: exceeded quota: quillo-quota, requested: limits.memory=256Mi, used: limits.memory=5Gi, limited: limits.memory=5Gi"
  - "limits.memory 5Gi 5Gi"
  - "app.kubernetes.io/managed-by=it-ops"
customer_commands:
  - kubectl -n quillo describe resourcequota quillo-quota
  - kubectl -n quillo describe deployment it-backup-agent
  - kubectl -n quillo top pods
fix: >-
  Gửi IT số liệu từ bundle: agent backup it-backup-agent mới nâng cấp khai limits.memory chiếm toàn bộ phần còn trống của
  quillo-quota (dùng thật vài MB). Đề nghị IT hạ requests/limits của agent về mức đo được, hoặc tăng quota của namespace
  thêm ít nhất phần agent cần; sau đó Job connector tạo được pod, make connector-once thoát 0.
prevention: >-
  Thoả thuận với IT rằng namespace quillo là ngân sách quota của quillo; mọi workload của IT trong đó (hay quota mới)
  phải báo FDE trước. Theo dõi tỷ lệ used/hard của ResourceQuota (cảnh báo khi phần trống nhỏ hơn pod lớn nhất của
  quillo cần) và cảnh báo khi Job connector có event FailedCreate hay không xong sau một chu kỳ.
---

# Báo cáo sự cố: Job connector không tạo được pod

## Tóm tắt

Job connector của mỗi chu kỳ được tạo nhưng không bao giờ có pod: API server từ chối tạo pod vì ResourceQuota
`quillo-quota` đã dùng hết `limits.memory` (`5Gi/5Gi`). Phần quota còn lại bị agent backup `it-backup-agent` của IT
(nhãn `managed-by=it-ops`) chiếm sau đợt bảo trì. Các pod đang chạy của quillo không bị ảnh hưởng, nên hỏi về hợp đồng
cũ vẫn bình thường; chỉ pod mới (connector, hay pod quillo nào bị khởi động lại) bị chặn.

## Bằng chứng (từ support bundle)

- `k8s/events.txt`: `FailedCreate ... is forbidden: exceeded quota: quillo-quota, requested: limits.memory=256Mi, used:
  limits.memory=5Gi, limited: limits.memory=5Gi` lặp lại cho Job connector.
- `k8s/quota.txt`: `limits.memory 5Gi 5Gi`.
- `k8s/describe-pods.txt`: pod `it-backup-agent-*` của IT, limits bộ nhớ lớn; `k8s/describe-jobs.txt`: Job `0 Active`,
  không pod nào.

## Nguyên nhân

Giới hạn của nền tảng (ResourceQuota của namespace) đã bị một workload khác dùng hết. Đây là `resource-limit`; không
phải thiếu RAM thật trên node (`memory-pressure`: pod chưa từng được tạo, không có OOM) và không phải lỗi cấu hình của
connector.

## Khắc phục và kiểm lại

Xem `fix`. Kiểm lại: `kubectl describe resourcequota` còn chỗ cho limits của connector (256Mi), `make connector-once`
thoát 0, hợp đồng mới có trong `GET /api/documents`.

## Phòng ngừa

Xem `prevention`.
