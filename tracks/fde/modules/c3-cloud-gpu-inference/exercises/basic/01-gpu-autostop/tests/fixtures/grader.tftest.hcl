mock_provider "aws" {
  mock_data "aws_ssm_parameter" {
    defaults = {
      value = "ami-0123456789abcdef0"
    }
  }
}

variables {
  run_id      = "r1"
  ttl_minutes = 45
}

run "three_layers_of_autostop" {
  command = apply

  assert {
    condition     = aws_instance.gpu.instance_type == "g4dn.xlarge"
    error_message = "máy GPU là g4dn.xlarge (T4 16 GB)"
  }

  assert {
    condition     = aws_instance.gpu.instance_market_options[0].market_type == "spot" && tonumber(aws_instance.gpu.instance_market_options[0].spot_options[0].max_price) == var.max_price_usd && aws_instance.gpu.instance_market_options[0].spot_options[0].spot_instance_type == "one-time"
    error_message = "lớp 1: spot một lần (one-time), có max_price lấy từ var.max_price_usd"
  }

  assert {
    condition     = aws_instance.gpu.instance_initiated_shutdown_behavior == "terminate"
    error_message = "lớp 2: tắt từ trong máy thì terminate, không stop (ổ stop vẫn tính tiền)"
  }

  assert {
    condition     = strcontains(aws_instance.gpu.user_data, "shutdown -h +45")
    error_message = "lớp 3: user-data hẹn shutdown -h +<ttl_minutes>"
  }

  assert {
    condition     = length(aws_security_group.gpu.ingress) == 0 && aws_instance.gpu.metadata_options[0].http_tokens == "required"
    error_message = "không luật vào nào (quản trị qua SSM), IMDSv2 bắt buộc"
  }

  assert {
    condition     = toset(aws_instance.gpu.vpc_security_group_ids) == toset([aws_security_group.gpu.id])
    error_message = "máy chỉ mang đúng aws_security_group.gpu"
  }

  assert {
    condition     = length(aws_instance.gpu.root_block_device) > 0 && alltrue([for d in aws_instance.gpu.root_block_device : d.encrypted])
    error_message = "ổ root phải mã hoá"
  }

  assert {
    condition     = strcontains(aws_instance.gpu.user_data, "fde-deadline.timer") && strcontains(aws_instance.gpu.user_data, "OnBootSec")
    error_message = "hạn tắt phải sống qua reboot: user-data cài systemd timer kiểm hạn mỗi phút (fde-deadline.timer)"
  }

  assert {
    condition     = aws_iam_role_policy_attachment.ssm.role == aws_iam_role.gpu.name && aws_instance.gpu.iam_instance_profile == aws_iam_instance_profile.gpu.name
    error_message = "máy mang instance profile có AmazonSSMManagedInstanceCore"
  }
}

run "ttl_over_two_hours" {
  command = plan

  variables {
    ttl_minutes = 121
  }

  expect_failures = [var.ttl_minutes]
}

run "price_above_cap" {
  command = plan

  variables {
    max_price_usd = 0.6
  }

  expect_failures = [var.max_price_usd]
}
