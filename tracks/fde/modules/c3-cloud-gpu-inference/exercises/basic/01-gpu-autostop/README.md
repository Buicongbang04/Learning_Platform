---
title: "Máy GPU spot tự tắt, kể cả sau reboot"
level: basic
services: []
files:
  - path: starter/gpu/main.tf
    note: Máy GPU, SG, role bạn viết
  - path: starter/gpu/user_data.sh.tftpl
    note: User-data hẹn giờ tắt
  - path: starter/gpu/variables.tf
    note: Thêm ttl_minutes và max_price_usd
  - path: starter/budget
    note: Budget tháng của C3, tới 10 USD (đã có; apply trước mọi thứ)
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

Máy GPU quên tắt qua đêm là cách nhanh nhất làm hỏng ngân sách của một lab. Bài này dựng máy `g4dn.xlarge` với các lớp tự tắt
độc lập, và nói thật lớp nào chặn cái gì: **hạn tắt** giới hạn thời gian (kể cả sau reboot), **tắt là terminate** chặn ổ còn
tính tiền, **trần giá spot** chỉ giới hạn giá mỗi giờ chứ không giới hạn số giờ.

## Đề bài

**Chỉ khi bạn tự chọn chạy cloud thật** (bỏ qua nếu làm trên máy mình): `starter/budget/` (đã có) là budget tháng của C3, hạn mức tới 10 USD. Apply nó trước khi chạy test live
nào của C3: `TF_VAR_alert_email=<email> tofu -chdir=starter/budget apply`. Test live kiểm budget bằng
`fdecloud.require_budget` và skip nếu chưa có. Budget chỉ gửi email, không dừng máy.

Trong `starter/gpu/`:

- `variables.tf`: thêm `ttl_minutes` (số nguyên 5–120, mặc định 60) và `max_price_usd` (trong (0; 0,4], mặc định 0,3), có
  validation.
- `user_data.sh.tftpl`:
  - lệnh đầu tiên (sau shebang và chú thích) là `shutdown -h +${ttl_minutes}`;
  - sau đó ghi hạn tuyệt đối (giây epoch) vào `/etc/fde-deadline`, cài script `/usr/local/sbin/fde-deadline` tắt máy khi đã
    quá hạn, và systemd `fde-deadline.service` cùng `fde-deadline.timer` (`OnBootSec=1min`, `OnUnitActiveSec=1min`), rồi
    `systemctl enable --now fde-deadline.timer`. `shutdown -h +N` mất sau reboot; timer thì không.
- `main.tf`:
  - AMI từ tham số SSM công khai `/aws/service/deeplearning/ami/x86_64/base-oss-nvidia-driver-gpu-ubuntu-22.04/latest/ami-id`
    (có sẵn driver NVIDIA và Docker);
  - `aws_security_group.gpu` không có luật vào nào (ra 443 để tải image và model);
  - `aws_iam_role.gpu`, `aws_iam_role_policy_attachment.ssm` (`AmazonSSMManagedInstanceCore`), `aws_iam_instance_profile.gpu`;
  - `aws_instance.gpu`: `g4dn.xlarge`, chỉ SG `aws_security_group.gpu`, `instance_market_options` spot `one-time` với
    `max_price = var.max_price_usd`, `instance_initiated_shutdown_behavior = "terminate"`, user-data từ template, IMDSv2 bắt
    buộc, ổ root gp3 mã hoá;
  - output `instance_id`.

Chỉ dùng các loại tài nguyên `aws_security_group`, `aws_iam_role`, `aws_iam_role_policy_attachment`,
`aws_iam_instance_profile`, `aws_instance`: máy có IP public trong VPC mặc định, nên một luật SG tách rời
(`aws_vpc_security_group_ingress_rule`, `aws_security_group_rule`) là cách mở cổng 22 ra internet mà không sửa SG.

## Tiêu chí đạt

`tests/test_gpu_autostop.py`:

- `test_gpu_static_autostop`: user-data điền `ttl_minutes = 37` có `shutdown -h +37` là lệnh đầu tiên và cài
  `fde-deadline.timer`; `main.tf` đặt `instance_initiated_shutdown_behavior = "terminate"`.
- `test_offline_plan_and_secrets`: danh sách loại tài nguyên cho phép, rồi `fdecloud.static_check` với
  `tests/fixtures/grader.tftest.hcl` (mock provider): các lớp tắt, timer, chỉ SG của bài, ổ root mã hoá, không luật vào,
  IMDSv2, instance profile; `ttl_minutes = 121` và `max_price_usd = 0,6` bị từ chối; `secret_problems` rỗng.
- `test_live_spot_with_autostop` (cloud thật, có phí, mặc định SKIP; cần đủ ba điều kiện với trần 10 USD): apply với TTL 15
  phút, kiểm máy là spot và thuộc tính tắt là `terminate`, destroy, `leftovers` rỗng. Cần budget của C3 (ở trên). Tài khoản mới thường có quota spot G
  bằng 0: xem basic 03. **Chưa kiểm trên cloud thật.**

## Gợi ý

### Gợi ý 1

Spot `one-time` không tự dựng lại máy sau khi bị thu hồi hay tự tắt; `persistent` thì có, và máy "tắt rồi" lại chạy tiếp.

### Gợi ý 2

`shutdown -h +N` đặt đầu user-data vì lệnh sau có thể lỗi hay treo. Nó chỉ sống trong bộ nhớ của lần khởi động đó; user-data
chỉ chạy ở lần khởi động đầu tiên, nên sau reboot chỉ còn timer giữ hạn.
