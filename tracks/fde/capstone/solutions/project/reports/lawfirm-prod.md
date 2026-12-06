# Cài và tích hợp trên cluster production của phòng pháp chế (lawfirm-prod)

k3s do IT tập đoàn quản; `fde` chỉ có kubeconfig trong namespace `quillo` (PSA restricted, ResourceQuota, LimitRange chỉ
`max`, NetworkPolicy `default-deny` ingress + egress trừ DNS), không sudo, không Docker trên jump host. Registry nội bộ
HTTP `10.0.2.101:5000`. Cài và cập nhật bằng `make deploy SITE=lawfirm-prod`; connector chạy tay bằng
`make connector-once SITE=lawfirm-prod`.

## M06: lỗi gặp khi cài, theo thứ tự

| # | Triệu chứng | Nguyên nhân | Xử lý |
| --- | --- | --- | --- |
| 1 | `sudo` đòi mật khẩu; `docker: command not found` | Jump host không sudo, không Docker; cluster là k3s | Installer riêng cho k3s (`delivery/k3s/install.sh`) chạy bằng `fde`, chỉ dùng `kubectl`, `helm`, `python3` |
| 2 | Helm `deployed`, không pod nào; event `FailedCreate ... maximum cpu usage per Pod is 2. No limit is specified` | LimitRange chỉ có `max`, quota đếm `requests`/`limits`; chart để `resources: {}` | `resources` đủ cho mọi container và initContainer `models` trong `deploy/values-lawfirm.yaml`, tổng `requests.cpu` 600m |
| 3 | `violates PodSecurity "restricted:latest"` | Chart không đặt securityContext | `podSecurityContext`/`containerSecurityContext` chung, `runAsUser` riêng cho pgvector (999) và llama.cpp (65534) |
| 4 | `ErrImagePull ... 10.0.2.101:5000/quillo-api:1.0.0: not found` | Registry nội bộ chỉ có cái đã đẩy; `quillo-models` không có trong bundle | `ops/models_image.py` dựng `quillo-models` tại chỗ; `tools/push_images.py` (thư viện chuẩn Python) đẩy OCI archive qua Registry API v2 |
| 5 | Pod `Running`, api không `Ready`; `/healthz` 503 `db/llm/embed: false` | `default-deny` chặn mọi luồng giữa pod | `deploy/networkpolicy.yaml`: đúng các luồng api→db/llm/embed, worker→db/embed; db/llm/embed không egress |

## M07: lỗi gặp khi tích hợp, theo thứ tự

| # | Triệu chứng | Nguyên nhân | Xử lý |
| --- | --- | --- | --- |
| 1 | Token thật của luật sư: `503 IdP (OIDC) không phản hồi` | `default-deny` chặn egress của api tới Keycloak `10.0.2.102:8080` (JWKS, discovery) | `quillo-api-to-idp` trong `deploy/networkpolicy-integration.yaml` (ipBlock `/32`, cổng 8080) |
| 2 | Đăng nhập được, `GET /api/me` trả `groups: []`, không thấy tài liệu nào | Client `quillo` của Keycloak không có mapper nhóm (cấu hình mặc định) | `integration/idp-request.json`: một `oidc-group-membership-mapper`, `full.path` false |
| 3 | `kubectl apply` ConfigMap của connector: `metadata.annotations: Too long` | Apply phía client lưu cả object (hai wheel ~260 KB) vào annotation `last-applied-configuration` (giới hạn 256 KiB) | `kubectl apply --server-side` |
| 4 | Job connector `FailedCreate` / kết nối SMB timeout | PSA + LimitRange áp cả cho pod của Job; `default-deny` chặn egress tới `10.0.2.103:445` | securityContext + resources trong CronJob; `quillo-connector` (egress share + db), `quillo-db-from-connector` |
| 5 | Xoá hợp đồng trên share, luật sư vẫn hỏi ra được nó | quillo 1.0.0 không có API xoá tài liệu | Connector xoá đúng một dòng `documents` khớp cả `doc_id` lẫn đường dẫn đã lưu (chunk xoá theo khoá ngoại) và bản trong `done/`; đã gửi product yêu cầu API xoá (rủi ro tạm: worker đang nạp đúng tệp đó có thể ghi lại dòng; connector phải giữ mật khẩu DB) |
| 6 | Sửa hợp đồng trên share, quillo có hai bản cùng đường dẫn | `doc_id` là sha nội dung: bản mới là tài liệu mới, bản cũ không ai gỡ | Connector nhớ sha bản đã giao, gỡ bản cũ sau khi giao bản mới |

## Tài nguyên trong namespace `quillo` (để IT duyệt)

- Release Helm `quillo` (chart `quillo-1.0.0` của bundle): Deployment `quillo-api`, `-worker`, `-llm`, `-embed`,
  StatefulSet `quillo-db`, Service, PVC `data-quillo-db-0`, `quillo-inbox`, Secret `quillo-auth` (chart sinh, giữ khi
  uninstall).
- NetworkPolicy `quillo-api`, `-worker`, `-db`, `-llm`, `-embed`; khi bật tích hợp thêm `quillo-api-to-idp`,
  `quillo-connector`, `quillo-db-from-connector`. `default-deny` không đổi.
- Khi bật tích hợp: Secret `quillo-oidc` (client secret), `quillo-connector-smb` (mật khẩu `svc-quillo`), ConfigMap
  `quillo-connector` (mã + `smbprotocol`/`pyspnego` wheel), PVC `quillo-connector-state` (64 Mi), CronJob
  `quillo-connector` (`*/15 * * * *`, `concurrencyPolicy: Forbid`, Job xoá sau 24 giờ).
- Trên jump host: `~/quillo/releases/<bản>` (khớp `manifest.json`), `~/quillo/install.log`. Secret không bao giờ ghi ra
  đĩa của jump host: `make deploy` gửi tar hai tệp qua stdin của SSH, installer đọc vào bộ nhớ rồi `kubectl apply`.

## Yêu cầu gửi IT

1. Keycloak: thêm mapper nhóm cho client `quillo` và thay redirect URI bằng URL production
   (`integration/idp-request.json`).
2. Mạng: xác nhận cluster được nói chuyện với `10.0.2.102:8080` (Keycloak) và `10.0.2.103:445` (file share); trong
   namespace đã có NetworkPolicy riêng cho đúng hai luồng đó.
3. Tài khoản `svc-quillo` chỉ đọc share `contracts` là đủ; connector không cần ghi.
