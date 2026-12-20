---
title: "Máy private trong account khách, cài bằng SSM"
level: intermediate
services: []
files:
  - path: starter/site/compute.tf
    note: Bucket bundle, role và máy bạn viết
  - path: starter/site/network.tf
    note: VPC private, endpoint, SG (đã có, như module 19 basic 03)
  - path: starter/site/providers.tf
    note: Provider dùng profile của account khách (đã có)
  - path: starter/site/variables.tf
    note: Biến (đã có)
  - path: starter/site/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_private_ec2_ssm.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c1-aws-byoc/exercises/intermediate/01-private-ec2-ssm -q
---

## Mục tiêu

Làm thật điều module 19 chỉ plan: một máy trong account khách **không có đường ra internet**, không IP public, không cổng SSH,
nhận bundle quillo qua S3 gateway endpoint và được cài bằng SSM Run Command. Đây là cách cài air-gapped của capstone (M03),
chỉ khác là "USB" ở đây là một bucket trong chính account khách.

## Đề bài

`network.tf` đã có VPC, hai subnet private, route table không route nào ra ngoài, bốn interface endpoint (`ssm`,
`ssmmessages`, `ec2messages`, `kms`) và S3 gateway endpoint. Viết `starter/site/compute.tf`:

- `data "aws_ssm_parameter" "al2023"`: AMI Amazon Linux 2023 từ tham số công khai
  `/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64` (có sẵn SSM agent và AWS CLI).
- `aws_s3_bucket.bundle`: tên chứa `var.run_id`, `force_destroy = true`; `aws_s3_bucket_public_access_block.bundle` bật
  cả bốn cờ.
- `aws_iam_role.app` (trust `ec2.amazonaws.com`), `aws_iam_role_policy_attachment.ssm` gắn
  `AmazonSSMManagedInstanceCore`, `aws_iam_role_policy.bundle` chỉ `s3:GetObject` trên `<bucket>/*`,
  `aws_iam_instance_profile.app`.
- `aws_instance.app`: `t3.large`, AMI ở trên, trong một subnet private, chỉ SG `aws_security_group.app`,
  `associate_public_ip_address = false`, IMDSv2 bắt buộc, ổ root gp3 mã hoá ≤ 30 GiB.
- Output `instance_id`, `bundle_bucket`.

Chỉ được dùng các loại tài nguyên trong danh sách ở test (VPC, subnet, route table, SG, endpoint, instance, IAM role và
policy, instance profile, bucket S3 và public access block).

## Tiêu chí đạt

`tests/test_private_ec2_ssm.py`:

- `test_offline_plan_types_and_secrets`: danh sách loại tài nguyên cho phép, `fdecloud.static_check` với
  `tests/fixtures/grader.tftest.hcl` (mock provider) kiểm mọi ý ở trên, `secret_problems` rỗng.
- `test_live_install_over_ssm` (cloud thật, có phí, mặc định SKIP; cần đủ ba điều kiện của lab, `FDE_AWS_CUSTOMER_PROFILE`
  và `FDE_C1_BUNDLE_DIR` trỏ thư mục bundle của capstone M02): apply vào account khách, đưa bundle lên bucket, chờ máy
  đăng ký với SSM, chạy `install.sh` và `verify.sh` của bundle qua `AWS-RunShellScript` (cài `docker` từ kho của Amazon Linux
  qua S3 gateway endpoint), kiểm máy không có IP public, destroy, `leftovers` rỗng. Thiết lập mất khoảng 30–45 phút:
  **chạy bằng terminal**, không qua app (vượt mốc 300 s). **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Máy không ra internet vẫn nói chuyện được với SSM nhờ ba interface endpoint `ssm`, `ssmmessages`, `ec2messages` và DNS
riêng của VPC. Thiếu một cái thì máy không bao giờ "Online" trong Fleet Manager.

### Gợi ý 2

Kho gói của Amazon Linux 2023 nằm trên S3 của chính AWS, nên `dnf install` chạy được qua S3 gateway endpoint mà không cần NAT.
Đó là lý do chọn AL2023 thay vì một AMI cần kho ngoài.
