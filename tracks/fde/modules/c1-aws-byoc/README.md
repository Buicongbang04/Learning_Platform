# Cloud lab C1: triển khai vào account AWS "của khách"

Module 19 dạy BYOC trên LocalStack, miễn phí và không rủi ro. Lab này mở rộng thành một lần triển khai đầy đủ,
thiết kế và chấm **trên máy bạn**: hai account (vendor và customer), role chéo account có boundary, một máy private không có đường ra internet nhận
bundle quillo qua S3 và được cài bằng SSM, rồi dọn sạch tới mức `leftovers` không còn gì.

Phần chấm mặc định chạy offline trên máy bạn: `fdecloud.static_check` (mock provider), lint IAM, quét secret, bảng chi phí,
và script dọn chạy với `tofu` giả. Phần apply thật là opt-in ba lớp (`FDE_CLOUD_LIVE=1`, profile SSO riêng, trần ngân sách) và
mặc định skip. **Phần live của lab chưa được kiểm trên cloud thật** lúc dựng; mỗi `SOLUTION.md` ghi rõ.

**Không cần tài khoản cloud, không tốn tiền.** Bài đạt khi các test offline xanh. Test `test_live_*` mặc định SKIP và
không tính vào việc hoàn thành lab; mục 1 và các lệnh `leftovers`, `sweep`, budget chỉ cần làm nếu bạn tự chọn chạy cloud
thật. Không chạy thật thì đọc chúng như lý thuyết.

Sau lab này bạn sẽ:

- Chuẩn bị tài khoản lab đúng cách: SSO, credential ngắn hạn, không root, không access key dài hạn, budget trước mọi thứ.
- Tính và giữ chi phí một lần chạy dưới trần 5 USD, kể cả dòng dự phòng khi quên destroy.
- Dựng chuỗi quyền hai phía: role triển khai bên nhà cung cấp, role truy cập có boundary và ExternalId bên khách.
- Cài sản phẩm lên máy không có internet qua S3 gateway endpoint và SSM Run Command.
- Dọn theo thứ tự cố định và chứng minh sạch bằng `fdecloud leftovers`.

## 1. Chuẩn bị tài khoản (chỉ khi chạy cloud thật)

Lab cần **hai account** AWS: vendor (đóng vai nhà cung cấp) và customer (đóng vai khách). Tốt nhất là hai account con trong
một AWS Organization chỉ dùng cho lab, không chung account có dữ liệu thật.

- Không dùng user root, kể cả để thử nhanh. Root chỉ để thiết lập ban đầu, có MFA phần cứng, rồi cất đi.
- Không tạo access key dài hạn (`AKIA...`). Dùng **IAM Identity Center** (SSO): đăng nhập trình duyệt có MFA, CLI nhận credential
  sống vài giờ. Cách tạo profile SSO: [DevOps 08 advanced 02](../../../devops/modules/08-iac-provisioning/exercises/advanced/02-real-aws-budget-sandbox/README.md).
- Tạo hai profile, ví dụ `fde-vendor` và `fde-customer`, mỗi profile một permission set chỉ đủ cho lab: IAM (role, policy,
  instance profile), EC2 và VPC, S3, SSM, Budgets, KMS, trong một region.
- Đặt trong `setup/.env` (không commit): `FDE_AWS_VENDOR_PROFILE`, `FDE_AWS_CUSTOMER_PROFILE`, `FDE_AWS_REGION`,
  `FDE_CLOUD_BUDGET_USD=5`, `FDE_CLOUD_ALERT_EMAIL`. Bật `FDE_CLOUD_LIVE=1` chỉ trong terminal của lần chạy.

Profile tên `default` bị `fdecloud` từ chối. Mọi biến `AWS_*` có sẵn trong shell bị bỏ khỏi env của test live
([setup/fde/CLOUD.md](../../../../setup/fde/CLOUD.md), mục "Biến của test live").

## 2. Chi phí và ngân sách

| Phần | Bài | Ước tính một lần chạy |
| --- | --- | --- |
| Budget tháng 5 USD, cảnh báo ACTUAL 80%, FORECASTED 100% | basic 01 | 0 USD |
| Role vendor, customer, boundary | basic 03 | 0 USD |
| Máy `t3.large`, 8 ENI endpoint, ổ gp3, bucket trong 3 giờ | intermediate 01, 02 | khoảng 0,52 USD |
| Dự phòng: quên destroy thêm 12 giờ | | khoảng 1,96 USD |
| **Tổng** | | **khoảng 2,48 USD**, trần `FDE_CLOUD_BUDGET_USD ≤ 5` |

Mọi bảng chi phí của C1 giả định region `us-east-1`, giá on-demand, ngày lấy giá 2026-12-21; nguồn và từng dòng ở `COST.md`
của basic 02. Kiểm lại bảng giá trước khi chạy.

Thứ tự bắt buộc: **apply budget trước mọi thứ**, gỡ budget sau cùng. Budget nằm ở **account customer**, nơi máy, endpoint và
ổ tính tiền (account vendor của lab chỉ có IAM, không tốn gì). Kiểm trước khi chạy live:
`uv run python -m fdecloud budget aws --profile <profile customer> --cap 5`. Test live của basic 03 và intermediate 01 gọi
`fdecloud.require_budget` và skip khi account customer chưa có budget COST ≤ 5 USD.

**Budget chỉ cảnh báo.** Budget không gắn action chỉ gửi email khi vượt ngưỡng; số chi tiêu của AWS trễ nhiều giờ, có khi
một ngày; nó không dừng máy nào. Chặn cứng duy nhất là teardown: `tofu destroy`, rồi `fdecloud leftovers` rỗng.

```mermaid
flowchart LR
    B[Budget 5 USD<br/>basic 01] --> R[Role hai phía<br/>basic 03]
    R --> S[Site private<br/>intermediate 01]
    S --> T[teardown.sh<br/>destroy + leftovers]
    T -->|sạch| X[Gỡ budget]
    T -->|còn sót| W[sweep --run-id] --> T
```

## 3. Hai account, hai phía cho phép

AssumeRole chéo account cần Allow ở **cả hai** phía (module 19 mục 2):

```mermaid
sequenceDiagram
    participant D as Role triển khai (vendor)
    participant STS as STS
    participant A as Role truy cập (customer)
    D->>STS: AssumeRole(ARN của A, ExternalId)
    STS->>STS: identity policy của D có Allow sts:AssumeRole trên ARN của A?
    STS->>STS: trust policy của A có Principal = ARN của D và đúng ExternalId?
    STS-->>D: credential 1 giờ, quyền = policy của A giao boundary của khách
```

Basic 03 trỏ Principal vào **đúng ARN role triển khai**, không phải `:root` của account vendor, và cho role triển khai chỉ một
ARN đích. Boundary do khách giữ cắt quyền của role truy cập xuống phần vận hành (Describe, SSM), cấm mọi hành động IAM.

## 4. Máy private cài bằng SSM

Máy ở intermediate 01 không có IP public, không NAT, không cổng SSH. Nó nói chuyện với AWS qua bốn interface endpoint (`ssm`,
`ssmmessages`, `ec2messages`, `kms`) và lấy bundle, cả gói `docker` của Amazon Linux 2023, qua S3 gateway endpoint miễn phí.
Bạn không đăng nhập vào máy: test gửi `AWS-RunShellScript` qua SSM, chạy `install.sh` và `verify.sh` của bundle capstone (M02),
và mọi lệnh để lại vết trong SSM và CloudTrail của account khách. Đây là cài air-gapped của M03 với "USB" là một bucket.

## 5. Dọn dẹp

1. `teardown.sh` (intermediate 02): `tofu destroy` cho site (thử lại một lần), rồi
   `uv run python -m fdecloud leftovers aws --run-id <run_id>` ở cả hai account.
2. Còn sót: `uv run python -m fdecloud sweep aws --run-id <run_id>` để xem, thêm `--yes` để xoá. Sweep chỉ xoá tài nguyên mang
   đúng tag `fde-run` của lần chạy đó.
3. Destroy lỗi: đọc lỗi trước khi chạy lại. Hay gặp: bucket còn đối tượng (thiếu `force_destroy`), ENI của endpoint chưa nhả
   khi xoá SG (chạy lại sau một phút), state bị khoá do lần trước bị ngắt (`tofu force-unlock <id>`).
4. Sạch rồi mới gỡ budget: `teardown.sh ... --with-budget`.

Test live tự chạy `destroy` trong `finally` (`fdecloud.live_stack`) và đòi `leftovers` rỗng.

## 6. Ôn nhanh: module 19 và track DevOps

- Cross-account role, ExternalId, boundary, SCP, VPC endpoint, state theo khách: [module 19](../19-cloud-iac/README.md).
- IAM đánh giá request ra sao: [DevOps 14 mục 2](../../../devops/modules/14-cloud-serverless/README.md).
- OpenTofu, state, budget trên AWS thật có trách nhiệm: [DevOps 08](../../../devops/modules/08-iac-provisioning/README.md).
- Cài air-gapped và bundle: capstone M02, M03.

## 7. Tài liệu tham khảo

- AWS: [Cross-account access using roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/tutorial_cross-account-with-roles.html);
  [The confused deputy problem](https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html);
  [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html);
  [Revoking IAM role temporary security credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html).
- Mạng và SSM: [Use VPC endpoints for Systems Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/setup-create-vpc.html);
  [Gateway endpoints for Amazon S3](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-s3.html).
- Chi phí: [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html);
  [AWS PrivateLink pricing](https://aws.amazon.com/privatelink/pricing/).
- Track này: `setup/fde/CLOUD.md`, `fdecloud.py`.
