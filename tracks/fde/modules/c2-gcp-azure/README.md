# Cloud lab C2: cùng bài trên GCP (và khác biệt khi khách dùng Azure)

Lab C1 dựng BYOC trên AWS. Khách tiếp theo của bạn có thể dùng GCP hay Azure, và mỗi khái niệm của C1 đổi tên, đổi cách hoạt
động. Lab này mặc định làm lại C1 cho **GCP, thiết kế và chấm trên máy bạn**: budget trên billing account, nhà cung cấp impersonate
service account của khách thay cho role chéo account, VM không external IP quản trị qua IAP, cài từ bucket qua Private Google
Access, rồi dọn và kiểm bằng `fdecloud leftovers gcp`. Azure có ở phần advanced: bảng khác biệt và một tình huống khách thật.

Phần chấm mặc định chạy offline: `fdecloud.static_check` với mock provider `google`, luật IAM công bố, quét secret, bảng chi
phí, script dọn với `tofu` giả. Phần live là opt-in ba lớp và mặc định skip. **Phần live của lab chưa được kiểm trên cloud
thật** lúc dựng.

**Không cần tài khoản cloud, không tốn tiền.** Bài đạt khi các test offline xanh. Test `test_live_*` mặc định SKIP và
không tính vào việc hoàn thành lab; mục 1 và các lệnh `leftovers`, `sweep`, budget chỉ cần làm nếu bạn tự chọn chạy cloud
thật. Không chạy thật thì đọc chúng như lý thuyết.

Sau lab này bạn sẽ:

- Chuẩn bị project GCP cho lab: billing account, quyền tạo budget, service account riêng, không dùng key JSON lâu dài nếu tránh
  được.
- Dựng budget GCP bằng IaC và tính chi phí một lần chạy.
- Cho nhà cung cấp vào bằng impersonate một service account cụ thể, và biết vì sao không cấp ở mức project.
- Dựng VM không external IP, quản trị qua IAP, lấy bundle qua Private Google Access.
- Đọc nhanh khác biệt IAM và mạng giữa AWS, GCP, Azure khi khách đổi cloud.

## 1. Chuẩn bị tài khoản (chỉ khi chạy cloud thật)

- Một **project riêng** cho lab, gắn một billing account. Không dùng project có dữ liệu thật.
- Quyền: trên project, role đủ cho Compute, Storage, IAM service account, IAP; trên billing account, `Billing Account Costs
  Manager` (cần `billing.budgets.create`). Trong nhiều công ty billing account do người khác giữ: xin trước.
- Bật API: `compute`, `iap`, `cloudbilling`, `billingbudgets`, `monitoring`, `cloudasset`, `iamcredentials`.
- Danh tính chạy lab, cách nên dùng: **impersonate**. Tạo một service account cho lab (ví dụ `fde-lab@<project>.iam...`),
  cấp cho tài khoản người của bạn `roles/iam.serviceAccountTokenCreator` trên đúng service account đó, đăng nhập
  `gcloud auth login` và `gcloud auth application-default login`, rồi đặt `FDE_GCP_IMPERSONATE_SA=<email SA lab>`. OpenTofu
  (`GOOGLE_IMPERSONATE_SERVICE_ACCOUNT`) và `gcloud` (`CLOUDSDK_AUTH_IMPERSONATE_SERVICE_ACCOUNT`) đều mượn service account đó,
  không có key JSON nào trên máy.
- Cách thay thế: `FDE_GCP_CREDENTIALS_FILE` trỏ một key JSON của service account (`"type": "service_account"`): chỉ cho lab,
  để ngoài repo, xoá key sau lab. Trỏ tệp ADC người dùng (`authorized_user`) thì OpenTofu dùng được, còn `gcloud` dùng phiên
  `gcloud auth login` của bạn: tài liệu của gcloud mô tả `auth/credential_file_override` cho key service account, builder chưa
  kiểm nó với tệp `authorized_user`, nên `fdecloud` không đặt override cho loại tệp đó.
- `setup/.env` (không commit): `FDE_GCP_PROJECT`, `FDE_GCP_IMPERSONATE_SA` (hay `FDE_GCP_CREDENTIALS_FILE`),
  `FDE_GCP_BILLING_ACCOUNT`, `FDE_GCP_VENDOR_SA` (basic 03, mặc định là SA lab), `FDE_CLOUD_BUDGET_USD=5`, `FDE_CLOUD_ALERT_EMAIL`. Bật `FDE_CLOUD_LIVE=1` chỉ trong terminal
  của lần chạy.

Biến `GOOGLE_*` có sẵn trong shell bị bỏ khỏi env của test live ([setup/fde/CLOUD.md](../../../../setup/fde/CLOUD.md)).

## 2. Chi phí và ngân sách

| Phần | Bài | Ước tính một lần chạy |
| --- | --- | --- |
| Budget 5 USD trên billing account, kênh email | basic 01 | 0 USD |
| Service account, binding impersonate | basic 03 | 0 USD |
| VM `e2-standard-2`, disk 30 GB, bucket trong 3 giờ | intermediate 01, 02 | khoảng 0,22 USD |
| Dự phòng: quên destroy thêm 12 giờ | | khoảng 0,86 USD |
| **Tổng** | | **khoảng 1,08 USD**, trần `FDE_CLOUD_BUDGET_USD ≤ 5` |

Giá on-demand `us-central1`, ngày lấy giá 2026-12-21, nguồn ở `COST.md` của basic 02; kiểm lại trước khi chạy. Rẻ hơn C1 chủ
yếu vì Private Google Access miễn phí, còn interface endpoint của AWS tính theo giờ. Apply budget trước, gỡ sau cùng.

## 3. Nhà cung cấp vào project của khách: impersonate

```mermaid
sequenceDiagram
    participant V as SA nhà cung cấp
    participant IAM as IAM Credentials API
    participant K as SA vnd-ops (project khách)
    participant R as Tài nguyên của khách
    V->>IAM: generateAccessToken(K)
    IAM->>IAM: V có serviceAccountTokenCreator trên đúng K?
    IAM-->>V: token ngắn hạn mang danh tính K
    V->>R: gọi API bằng token, quyền = role của K
    Note over IAM,R: Cloud Audit Logs của khách ghi cả V và K
```

Không có ExternalId: member là một service account cụ thể của nhà cung cấp, mỗi khách cấp cho một service account riêng. Lỗi
cần tránh: cấp `roles/iam.serviceAccountTokenCreator` ở mức project, làm nhà cung cấp impersonate được mọi service account của
project. Basic 03 kiểm điều này bằng luật công bố.

## 4. VM private: IAP và Private Google Access

```mermaid
flowchart LR
    You[Máy bạn] -->|gcloud compute ssh<br/>--tunnel-through-iap| IAP[IAP<br/>35.235.240.0/20]
    IAP -->|tcp 22, OS Login| VM[VM e2-standard-2<br/>không external IP]
    VM -->|Private Google Access| GCS[(Bucket bundle)]
    VM -.->|không có đường| Internet((Internet))
```

Private Google Access là cờ của subnet, không phải tài nguyên tính phí; nó chỉ mở đường tới Google API, không tới kho gói
Debian. Bundle vì vậy mang theo gói Docker trong `debs/`, như cài air-gapped ở module 03 và capstone M03.

## 5. Dọn dẹp

1. `teardown.sh` (intermediate 02): `tofu destroy` cho site (thử lại một lần), rồi
   `uv run python -m fdecloud leftovers gcp --run-id <run_id>` (Cloud Asset Inventory, trễ vài phút sau khi xoá).
2. Còn sót: `fdecloud` không có `sweep` cho GCP; xoá tay theo danh sách rồi chạy lại `leftovers`. Thứ hay sót và lệnh xoá:
   - VM và disk gắn thêm (disk không `auto_delete`): `gcloud compute instances delete`, `gcloud compute disks delete`;
   - IP tĩnh (tính phí khi không gắn máy), vùng và toàn cầu: `gcloud compute addresses delete [--global]`;
   - snapshot, image, machine image: `gcloud compute snapshots delete`, `gcloud compute images delete`,
     `gcloud compute machine-images delete`;
   - Cloud Router và Cloud NAT (NAT tính theo giờ): `gcloud compute routers nats delete`, rồi `gcloud compute routers delete`;
   - forwarding rule (load balancer, Private Service Connect): `gcloud compute forwarding-rules delete [--global]`;
   - bucket: `gcloud storage rm -r gs://<bucket>`.
3. Destroy lỗi: đọc lỗi. Hay gặp: bucket còn đối tượng khi thiếu `force_destroy`, service account vừa xoá chưa kịp lan (chạy
   lại), API chưa bật.
4. Sạch rồi mới gỡ budget: `teardown.sh ... --with-budget`.

## 6. Khi khách dùng Azure

Bảng tra ở advanced 01, tình huống ở advanced 02. Ba điều nên nhớ: nhà cung cấp vào bằng **Azure Lighthouse** (ủy quyền
subscription hay resource group cho tenant nhà cung cấp, khách xem và xoá được) hay service principal đa tenant; danh tính của
máy là **Managed Identity**; máy không ra internet gọi Storage, Key Vault qua **Private Endpoint** kèm Private DNS zone. RBAC
của Azure gắn theo scope lồng nhau: gắn ở subscription là lan xuống mọi resource group.

## 7. Tài liệu tham khảo

- GCP: [Service account impersonation](https://cloud.google.com/iam/docs/service-account-impersonation);
  [Private Google Access](https://cloud.google.com/vpc/docs/private-google-access);
  [Using IAP for TCP forwarding](https://cloud.google.com/iap/docs/using-tcp-forwarding);
  [Create budgets with Terraform](https://cloud.google.com/billing/docs/how-to/budget-api-overview);
  [Cloud Asset Inventory: search resources](https://cloud.google.com/asset-inventory/docs/searching-resources).
- Azure: [Azure Lighthouse](https://learn.microsoft.com/azure/lighthouse/overview);
  [Managed identities](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview);
  [Private Endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
- Track này: lab C1, module 19, `setup/fde/CLOUD.md`, `fdecloud.py`.
