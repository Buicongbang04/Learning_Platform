# Cloud và IaC cho BYOC: triển khai vào account của khách

Khi khách nói "chạy trong account AWS của chúng tôi", FDE phải trả lời ba câu trước khi viết dòng OpenTofu đầu tiên: nhà
cung cấp vào account khách bằng cách nào mà không giữ "chìa khoá nhà", máy chạy sản phẩm không có đường ra internet thì lấy
bản cập nhật và khoá ở đâu, và 20 khách thì quản lý 20 cấu hình, 20 state ra sao. Module này dạy phần đó: role chéo account
với ExternalId, permission boundary và SCP của khách, VPC riêng tư chỉ có endpoint, khoá KMS của khách, module OpenTofu dùng
lại theo khách và state tách theo khách.

Mọi bài chạy được **không cần cloud thật và không tốn tiền**. Phần chấm chính chạy offline: lint IAM và bảng ca
must-allow/must-deny bằng `fdecloud`, `fdecloud.static_check` (fmt, validate, `tofu test` với mock provider trong sandbox
không mạng), quét secret. Phần apply thật chạy trên `localstack-devops` của track DevOps; không có LocalStack thì các test đó
skip. Cloud lab C1–C3 mở rộng các bài này sang AWS, GCP và GPU, cũng làm trên máy bạn.

Sau module này bạn sẽ:

- Thiết kế quyền truy cập của nhà cung cấp vào account khách: cross-account role, ExternalId, phiên có hạn, thu hồi.
- Đọc và làm việc trong khuôn chính sách của khách: permission boundary, SCP, quy ước tên.
- Dựng VPC riêng tư không IGW/NAT với interface và gateway endpoint; biết khi nào dùng peering, khi nào PrivateLink.
- Dùng khoá KMS do khách sở hữu: key policy, grant, ai xoá được khoá.
- Viết module OpenTofu dùng lại cho nhiều khách, tách state theo khách, kiểm offline bằng mock trước khi apply.

## 0. Cài đặt

| Thứ | Phiên bản | Cài và kiểm |
| --- | --- | --- |
| OpenTofu | 1.13.2 (ghim, như track DevOps) | Theo [setup/DEVOPS-TOOLS.md](../../../../setup/DEVOPS-TOOLS.md), kiểm `tofu version` |
| Provider `hashicorp/aws` | 6.12.0 (ghim) | Mirror offline: `uv run python -m fdecloud mirror` một lần (cần mạng); kiểm tĩnh sau đó chạy offline |
| `localstack-devops` (tuỳ chọn) | `localstack/localstack:4.4.0` | `docker compose -f setup/docker-compose.yml --profile devops up -d --wait localstack-devops`; kiểm `curl -s localhost:14566/_localstack/health` |

Luật lint IAM, quét secret, biến của test live: [setup/fde/CLOUD.md](../../../../setup/fde/CLOUD.md). Gỡ LocalStack:
`docker compose -f setup/docker-compose.yml --profile devops down`.

## 1. BYOC: account nhà cung cấp và account khách

```mermaid
flowchart LR
    subgraph V[Account nhà cung cấp]
        CI[CI / role triển khai<br/>vnd-deployer]
        CP[Control plane<br/>phiên bản mong muốn]
    end
    subgraph C[Account khách]
        R[Role vnd-access<br/>trust: account nhà cung cấp<br/>+ ExternalId]
        B[Permission boundary<br/>do Ban An ninh giữ]
        subgraph VPC[VPC riêng tư, không IGW/NAT]
            APP[Máy chạy quillo<br/>role vnd-acme-quillo-app]
            EP[Endpoint SSM, KMS<br/>gateway S3]
        end
        K[Khoá KMS của khách]
        S3[(Bucket dữ liệu)]
    end
    CI -- sts:AssumeRole + ExternalId --> R
    R -. bị giới hạn bởi .-> B
    APP --> EP --> K
    EP --> S3
```

Hai account, hai chủ. Nhà cung cấp giữ CI, control plane và kho artefact; khách giữ dữ liệu, khoá, mạng và **quyền thu hồi**.
Mọi thiết kế trong module trả lời câu hỏi của Ban An ninh: "nếu nhà cung cấp bị tấn công, kẻ tấn công làm được gì trong
account của tôi, và tôi cắt nó trong bao lâu?". Module 18 bài advanced 01 thiết kế control plane và data plane; module này
dựng phần hạ tầng.

## 2. Quyền chéo account: role, ExternalId, boundary, SCP

Cách IAM đánh giá một request (identity policy, resource policy, trust policy, boundary, SCP) và cú pháp role, trust policy,
`sts:ExternalId` đã có ở [DevOps 14 mục 2](../../../devops/modules/14-cloud-serverless/README.md). Mục này chỉ ghi phần khác
đi khi nhà cung cấp làm việc trong account của khách:

- **Hai account, hai phía phải cho phép.** AssumeRole chéo account cần Allow ở trust policy của role trong account khách
  **và** Allow `sts:AssumeRole` trên ARN role đó trong identity policy của danh tính bên nhà cung cấp. Thiếu một phía là
  `AccessDenied`, và mỗi phía chỉ thấy được nửa của mình.
- **ExternalId do nhà cung cấp sinh**, riêng mỗi khách, lưu trong hồ sơ khách (bài basic 01). Khách tự chọn thì khách A có thể
  chọn trùng của khách B.
- **Boundary và SCP thuộc về khách.** Khách buộc mọi role nhà cung cấp tạo phải mang boundary của họ bằng điều kiện
  `iam:PermissionsBoundary` trên `iam:CreateRole` của role triển khai (bài intermediate 02). Nhà cung cấp không thấy SCP, chỉ
  thấy `AccessDenied`; hỏi khách sớm.
- **Quyền thật là phần giao.** Một hành động chạy được khi có Allow ở policy của role, **và** boundary cũng Allow nó, **và** SCP
  cũng Allow nó (SCP mặc định `FullAWSAccess`, nhưng nhiều khách thay bằng danh sách cho phép), **và** không có Deny ở đâu cả.
  Boundary hay SCP thiếu Allow cũng chặn như một Deny, và chặn **im lặng**: apply thành công, ứng dụng lỗi lúc chạy.
  `fdecloud.allowed` hiện thực tập con của luật này để chấm bảng ca.

## 3. Mạng riêng tư: endpoint, peering, PrivateLink

Máy không có đường ra internet vẫn cần nói chuyện với dịch vụ AWS (bài basic 03):

| Loại | Dùng cho | Cách hoạt động | Chi phí |
| --- | --- | --- | --- |
| Gateway endpoint | S3, DynamoDB | Thêm route tới prefix list của dịch vụ vào route table | Không tính phí |
| Interface endpoint | SSM, KMS, ECR, CloudWatch Logs… | ENI trong subnet, private DNS trỏ tên dịch vụ về IP nội bộ | Theo giờ mỗi AZ và theo GB |

SSM Session Manager cần ba endpoint `ssm`, `ssmmessages`, `ec2messages`; thiếu một cái là không ai vào được máy. Kéo image
từ ECR cần `ecr.api`, `ecr.dkr` và S3. Mỗi dịch vụ quên là một lỗi timeout khó đoán.

Nối mạng của nhà cung cấp với mạng của khách:

- **VPC peering:** hai VPC thấy nhau như một mạng, cần CIDR không trùng, mở cả hai chiều; Ban An ninh thường không thích.
- **PrivateLink:** khách chỉ thấy **một dịch vụ** của nhà cung cấp qua interface endpoint trong VPC của họ; một chiều, CIDR trùng
  cũng được. Đây là cách SaaS kết nối riêng với khách mà không mở mạng.

## 4. Khoá KMS của khách

Dữ liệu của khách mã hoá bằng khoá **khách sở hữu** (customer managed key trong account khách): khách thu hồi là dữ liệu
không đọc được nữa, kể cả bởi nhà cung cấp. Ba lớp quyền:

- **Key policy** (bắt buộc với KMS, khác các dịch vụ khác): nói account hay role nào được dùng khoá. Không có dòng cho account
  thì IAM policy của role trong account cũng vô dụng.
- **IAM policy** của role ứng dụng: `kms:Decrypt`, `kms:GenerateDataKey` trên đúng ARN khoá (bài basic 02).
- **Grant:** quyền tạm, thu hồi được, dùng khi một dịch vụ cần khoá thay cho role (EBS, RDS).

Những quyền không bao giờ cấp cho nhà cung cấp: `kms:ScheduleKeyDeletion`, `kms:PutKeyPolicy`, `kms:*`. Bật xoay khoá tự động;
nhắc khách rằng xoá khoá là mất dữ liệu vĩnh viễn sau thời gian chờ.

## 5. OpenTofu theo khách: module, state, kiểm offline

- **Module dùng lại** (bài intermediate 01): mọi tên và ARN suy từ `var.customer`, policy tham chiếu thuộc tính tài nguyên của
  chính module, không ghi tay. Root của mỗi khách mỏng: backend, provider, một lời gọi module.
- **State tách theo khách:** mỗi khách một key state (tốt hơn: một bucket state trong account khách), mã hoá, versioning,
  khoá state (`use_lockfile`). State chứa secret dạng rõ; ai đọc được bucket state đọc được secret của mọi khách trong đó.
- **Quyền tối thiểu cho chính OpenTofu:** role triển khai chỉ làm được đúng việc của nó (bài intermediate 02 cho thấy khách
  sẽ ép điều này).
- **Kiểm trước khi apply:** `tofu fmt -check`, `validate`, `tofu test` với `mock_provider` (không cần credential hay mạng),
  lint IAM và quét secret. Các bài của module chấm đúng bằng chuỗi này qua `fdecloud.static_check`; ở dự án thật, cùng chuỗi
  chạy trong CI trước mỗi plan.

```mermaid
flowchart LR
    W[Viết module] --> F[fmt + validate]
    F --> T[tofu test<br/>mock_provider]
    T --> L[Lint IAM, quét secret]
    L --> P[plan trên LocalStack<br/>hoặc account thử]
    P --> A[apply theo khách<br/>qua CI, plan được duyệt]
```

## 6. Ôn nhanh: OpenTofu, Terraform và track DevOps

Cú pháp HCL, state, backend, import, `moved`, drift và test module đã có ở
[DevOps 08: IaC và provisioning](../../../devops/modules/08-iac-provisioning/README.md). Khác biệt cần biết khi khách dùng
Terraform thay OpenTofu: hai công cụ chung HCL và giao thức provider, nhưng license khác (Terraform BSL, OpenTofu MPL), một số
tính năng mới chỉ có ở một bên (OpenTofu: mã hoá state phía client; Terraform: tính năng mới
của Terraform Cloud), và tệp state của phiên bản mới có thể không đọc ngược được. Hỏi khách dùng công cụ và phiên bản nào, ghim
đúng bản đó trong CI.

## 7. Tài liệu tham khảo

- Lộ trình vai trò: [roadmap.sh: Forward Deployed Engineer](https://roadmap.sh/forward-deployed-engineer).
- AWS IAM: [Cross-account access with external ID](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-user_externalid.html);
  [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html);
  [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html);
  [Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html).
- Mạng: [VPC endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html);
  [Session Manager without internet access](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html).
- KMS: [Key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html);
  [Grants](https://docs.aws.amazon.com/kms/latest/developerguide/grants.html).
- OpenTofu: [Testing (`tofu test`, `mock_provider`)](https://opentofu.org/docs/cli/commands/test/);
  [S3 backend](https://opentofu.org/docs/language/settings/backends/s3/);
  [Migrating from Terraform](https://opentofu.org/docs/intro/migration/).
- Track này: [module 18](../18-system-design-fde/README.md) (BYOC control plane), [setup/fde/CLOUD.md](../../../../setup/fde/CLOUD.md);
  Cloud lab C1 mở rộng module này thành một lần triển khai đầy đủ.
