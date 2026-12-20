---
title: "Máy GPU spot có ba lớp tự tắt"
level: basic
services: []
files:
  - path: starter/gpu/main.tf
    note: Máy GPU, SG, role bạn viết
  - path: starter/gpu/user_data.sh.tftpl
    note: User-data hẹn giờ tắt
  - path: starter/gpu/variables.tf
    note: Thêm ttl_minutes và max_price_usd
  - path: starter/gpu/providers.tf
    note: Provider (đã có)
  - path: starter/gpu/.gitignore
    note: Chặn state và tfvars (đã có)
  - path: starter/COST.md
    note: Chi phí của bài này (đã có)
  - path: tests/fixtures/grader.tftest.hcl
    note: Test OpenTofu với mock provider
  - path: tests/test_gpu_autostop.py
    note: Không sửa
run:
  - uv run pytest tracks/fde/modules/c3-cloud-gpu-inference/exercises/basic/01-gpu-autostop -q
---

## Mục tiêu

Máy GPU quên tắt qua đêm là cách nhanh nhất làm hỏng ngân sách của một lab. Bài này dựng máy `g4dn.xlarge` với **ba lớp tắt
độc lập**, để bất kỳ một lớp nào hỏng thì hai lớp kia vẫn chặn: giá spot có trần, máy tự `shutdown` sau một số phút, và
`shutdown` từ trong máy thì **terminate** chứ không stop.

## Đề bài

Trong `starter/gpu/`:

- `variables.tf`: thêm `ttl_minutes` (số nguyên 5–120, mặc định 60) và `max_price_usd` (trong (0; 0,4], mặc định 0,3), có
  validation.
- `user_data.sh.tftpl`: lệnh đầu tiên (sau shebang và chú thích) là `shutdown -h +${ttl_minutes}`.
- `main.tf`:
  - AMI từ tham số SSM công khai `/aws/service/deeplearning/ami/x86_64/base-oss-nvidia-driver-gpu-ubuntu-22.04/latest/ami-id`
    (có sẵn driver NVIDIA và Docker);
  - `aws_security_group.gpu` không có luật vào nào (ra 443 để tải image và model);
  - `aws_iam_role.gpu`, `aws_iam_role_policy_attachment.ssm` (`AmazonSSMManagedInstanceCore`), `aws_iam_instance_profile.gpu`;
  - `aws_instance.gpu`: `g4dn.xlarge`, `instance_market_options` spot `one-time` với `max_price = var.max_price_usd`,
    `instance_initiated_shutdown_behavior = "terminate"`, user-data từ template, IMDSv2 bắt buộc, ổ root gp3 mã hoá;
  - output `instance_id`.

Máy chạy trong VPC mặc định có IP public để tải image và model; không có cổng vào nào, quản trị qua SSM.

## Tiêu chí đạt

`tests/test_gpu_autostop.py`:

- `test_gpu_static_autostop`: user-data điền `ttl_minutes = 37` có `shutdown -h +37` là lệnh đầu tiên; `main.tf` đặt
  `instance_initiated_shutdown_behavior = "terminate"`.
- `test_offline_plan_and_secrets`: `fdecloud.static_check` với `tests/fixtures/grader.tftest.hcl` (mock provider): ba lớp tắt,
  không luật vào, IMDSv2, instance profile; `ttl_minutes = 121` và `max_price_usd = 0,6` bị từ chối; `secret_problems` rỗng.
- `test_live_spot_with_autostop` (cloud thật, có phí, mặc định SKIP; cần đủ ba điều kiện với trần 10 USD): apply với TTL 15
  phút, kiểm máy là spot và thuộc tính tắt là `terminate`, destroy, `leftovers` rỗng. Tài khoản mới thường có quota spot G
  bằng 0: xem basic 03. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Spot `one-time` không tự dựng lại máy sau khi bị thu hồi hay tự tắt; `persistent` thì có, và máy "tắt rồi" lại chạy tiếp.

### Gợi ý 2

`shutdown -h +N` đặt đầu user-data vì lệnh sau có thể lỗi hay treo (tải model hỏng), và user-data không có `set -e` vẫn
không bảo đảm chạy tới cuối.
