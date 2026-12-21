---
title: "Nhà cung cấp impersonate service account của khách"
level: basic
services: []
files:
  - path: starter/access/main.tf
    note: Service account và binding bạn viết
  - path: starter/access/variables.tf
    note: Biến (đã có)
  - path: starter/access/providers.tf
    note: Provider google (đã có)
  - path: starter/access/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_impersonation.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c2-gcp-azure/exercises/basic/03-impersonation -q
---

## Mục tiêu

GCP không có "role chéo account" và ExternalId. Cách tương đương: khách tạo một service account trong project của họ, cấp cho
nó đúng quyền vận hành, rồi cho service account của nhà cung cấp **impersonate** nó (lấy token ngắn hạn) bằng
`roles/iam.serviceAccountTokenCreator` trên **đúng service account đó**. Cấp role này ở mức project là lỗi kinh điển: nhà
cung cấp impersonate được mọi service account của project, kể cả service account có quyền owner.

## Đề bài

Viết `starter/access/main.tf` (project của khách là `var.project`):

- `google_service_account.vendor_ops`: `account_id` chứa `var.run_id` (tối đa 30 ký tự).
- Quyền vận hành cho service account đó ở mức project, bằng `google_project_iam_member`, chỉ role cụ thể (ví dụ
  `roles/compute.instanceAdmin.v1`, `roles/iap.tunnelResourceAccessor`).
- `google_service_account_iam_member.vendor_impersonates`: `service_account_id` là service account ở trên, `role =
  "roles/iam.serviceAccountTokenCreator"`, `member = "serviceAccount:${var.vendor_sa_email}"`.
- Output `customer_sa_email`.

Luật công bố, kiểm trên mọi khối `resource "google_..."` (dòng `resource` thụt đầu dòng cũng tính):

| Mã | Luật |
| --- | --- |
| `gcp-sa-key` | Không tạo `google_service_account_key`: không key JSON nào, quyền đi qua impersonate |
| `gcp-authoritative` | Không dùng `*_iam_binding` hay `*_iam_policy` (ghi đè quyền mà người khác đã cấp); chỉ `*_iam_member` |
| `gcp-literal` | Trong khối `*_iam_*`, `role` là chuỗi viết thẳng (`"roles/..."`, không biến, không local, không nội suy `${...}`); `member` là chuỗi bắt đầu bằng loại danh tính viết thẳng (`"serviceAccount:..."`, `"user:..."`, `"group:..."`; phần sau được nội suy) |
| `gcp-denied-role` | Không cấp `roles/owner`, `roles/editor`, `roles/viewer`, `roles/iam.serviceAccountAdmin`, `roles/iam.serviceAccountKeyAdmin` |
| `gcp-public-member` | `member` không là `allUsers`, `allAuthenticatedUsers` hay `domain:...` |
| `gcp-impersonation-scope` | `roles/iam.serviceAccountTokenCreator`, `roles/iam.serviceAccountUser`, `roles/iam.workloadIdentityUser` chỉ cấp bằng `google_service_account_iam_member` (trên một service account), không ở mức project, folder, organization |
| `gcp-impersonation-member` | Ba role trên chỉ cho `serviceAccount:...` |

Luật chỉ đọc chữ của tệp `.tf`, nên mọi thứ nó không đọc được (role qua biến hay local) bị coi là vi phạm thay vì bỏ qua.

## Tiêu chí đạt

`tests/test_impersonation.py`:

- `test_published_iam_rules`: có binding impersonate, mọi khối qua bảng luật ở trên. Với `SOLUTION=1`,
  `test_rules_catch_bad_bindings` và `test_rules_catch_bypasses` kiểm chính bộ luật (role qua local, nội suy, member qua
  biến, khối thụt đầu dòng, `roles/viewer`, `roles/iam.serviceAccountAdmin`, key JSON).
- `test_offline_plan_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock provider): binding
  trên đúng service account, đúng role và member, email nhà cung cấp sai dạng bị từ chối; `secret_problems` rỗng.
- `test_live_vendor_can_impersonate` (cloud thật, mặc định SKIP): service account bên nhà cung cấp là `FDE_GCP_VENDOR_SA`,
  hoặc chính `FDE_GCP_IMPERSONATE_SA` mà lab mượn (không cần key JSON nào). Apply, lấy token qua chuỗi impersonate
  (`--impersonate-service-account=<SA lab>,<SA khách>`), destroy, `leftovers gcp` rỗng. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

`google_service_account_iam_member` nhận `service_account_id` là **tên đầy đủ**
(`projects/<p>/serviceAccounts/<email>`), tức thuộc tính `.name` của `google_service_account`, không phải `.email`.

### Gợi ý 2

Mọi lần impersonate để lại vết trong Cloud Audit Logs của project khách (`GenerateAccessToken`), với cả hai danh tính: đó là
câu trả lời cho câu "chúng tôi thấy các anh làm gì bằng cách nào?".
