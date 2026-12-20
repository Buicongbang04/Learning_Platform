---
title: "Quyền tối thiểu cho quillo trong account của khách"
level: basic
services: []
files:
  - path: starter/permission.json
    note: Bạn viết permission policy của role ứng dụng
  - path: tests/test_quillo_permissions.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/19-cloud-iac/exercises/basic/02-quillo-permissions -q
---

## Mục tiêu

Ban an ninh của khách duyệt từng dòng policy trước khi cho role ứng dụng chạy trong account của họ. Policy rộng ("cho
`s3:*` trên mọi bucket cho nhanh") bị trả về, policy hẹp quá thì ứng dụng hỏng ở hiện trường. Bài này viết permission
policy tối thiểu cho quillo và chấm bằng **bảng ca phải cho phép, phải từ chối**, đúng cách ban an ninh của khách đọc nó.

## Đề bài

Viết `starter/permission.json` (IAM policy JSON) cho role ứng dụng quillo của khách `acme` (account `222222222222`, vùng
`ap-southeast-1`). Quillo cần:

- đọc và ghi đối tượng **chỉ** dưới tiền tố `quillo/` của bucket `acme-quillo-docs`, và liệt kê bucket đó;
- giải mã và sinh data key bằng **đúng** khoá KMS
  `arn:aws:kms:ap-southeast-1:222222222222:key/1b2c3d4e-0000-4000-8000-acme00000001`;
- đọc tham số SSM dưới đường dẫn `/quillo/acme/` (đọc một tham số và đọc theo đường dẫn). `ssm:GetParametersByPath` được xét
  trên ARN của **chính đường dẫn** (`…parameter/quillo/acme`), còn `ssm:GetParameter` trên ARN của từng tham số
  (`…parameter/quillo/acme/*`): policy cần cả hai ARN.

Không gì khác: không xoá đối tượng, không sửa bucket policy, không quản trị khoá, không ghi SSM, không IAM.

Bộ chấm dùng `fdecloud.allowed` (bộ đánh giá tập con của IAM: Allow khớp, Deny thắng, wildcard `*` và `?`) và **không** hỗ
trợ `Condition` hay biến `${...}`: dùng chúng thì test fail với lý do. Lint bằng `fdecloud.iam_problems(kind="permission")`
(không `*` trong Action, không `NotAction`, không `iam:PassRole` trên `*`, không `kms:*`; luật ở `setup/fde/CLOUD.md`).

## Tiêu chí đạt

`tests/test_quillo_permissions.py`:

- `test_permission_table`: 19 ca; test liệt kê mọi ca sai.

| Action | Resource | Kết quả |
| --- | --- | --- |
| `s3:GetObject` | `…acme-quillo-docs/quillo/contracts/hd-001.pdf` | cho phép |
| `s3:PutObject` | `…acme-quillo-docs/quillo/index/chunks.json` | cho phép |
| `s3:ListBucket` | `arn:aws:s3:::acme-quillo-docs` | cho phép |
| `kms:Decrypt`, `kms:GenerateDataKey` | khoá của acme | cho phép |
| `ssm:GetParameter` | `…parameter/quillo/acme/db-password` | cho phép |
| `ssm:GetParametersByPath` | `…parameter/quillo/acme` (ARN của chính đường dẫn) | cho phép |
| `ssm:GetParametersByPath` | `…parameter/quillo` (đường dẫn cha) | từ chối |
| `s3:GetObject` | `…acme-quillo-docs/finance/bao-cao-quy.xlsx` | từ chối |
| `s3:GetObject`, `s3:ListBucket` | bucket `beta-quillo-docs` | từ chối |
| `s3:DeleteObject` | `…acme-quillo-docs/quillo/…` | từ chối |
| `s3:PutBucketPolicy` | bucket acme | từ chối |
| `kms:Decrypt` | khoá khác (`…key/9f9f9f9f-…`) | từ chối |
| `kms:ScheduleKeyDeletion`, `kms:CreateGrant` | khoá của acme | từ chối |
| `ssm:GetParameter` | `…parameter/quillo/beta/db-password` | từ chối |
| `ssm:PutParameter` | `…parameter/quillo/acme/db-password` | từ chối |
| `iam:PassRole` | `arn:aws:iam::222222222222:role/admin` | từ chối |

- `test_permission_lint`: có statement và qua lint.

## Gợi ý

### Gợi ý 1

`s3:ListBucket` áp lên ARN của **bucket**; `GetObject`/`PutObject` áp lên ARN **đối tượng** (`bucket/khoá`).

### Gợi ý 2

Mỗi statement một mục đích, có `Sid` dễ đọc: ban an ninh của khách duyệt nhanh hơn.
