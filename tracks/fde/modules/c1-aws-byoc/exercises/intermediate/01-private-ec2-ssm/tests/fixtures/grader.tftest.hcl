mock_provider "aws" {
  mock_data "aws_ssm_parameter" {
    defaults = {
      value = "ami-0123456789abcdef0"
    }
  }
}

variables {
  run_id = "r1"
}

run "private_quillo_host" {
  command = apply

  assert {
    condition     = aws_instance.app.instance_type == "t3.large" && aws_instance.app.associate_public_ip_address == false
    error_message = "aws_instance.app: t3.large, không IP public"
  }

  assert {
    condition     = contains([for s in aws_subnet.private : s.id], aws_instance.app.subnet_id) && toset(aws_instance.app.vpc_security_group_ids) == toset([aws_security_group.app.id])
    error_message = "máy nằm trong subnet private và chỉ mang SG ứng dụng"
  }

  assert {
    condition     = aws_instance.app.metadata_options[0].http_tokens == "required"
    error_message = "IMDSv2 bắt buộc (http_tokens = required)"
  }

  assert {
    condition     = alltrue([for d in aws_instance.app.root_block_device : d.encrypted && d.volume_size <= 30])
    error_message = "ổ root mã hoá, không quá 30 GiB"
  }

  assert {
    condition     = aws_instance.app.ami == data.aws_ssm_parameter.al2023.value
    error_message = "AMI lấy từ tham số SSM công khai của Amazon Linux 2023 (có sẵn SSM agent)"
  }

  assert {
    condition     = aws_iam_instance_profile.app.role == aws_iam_role.app.name && aws_instance.app.iam_instance_profile == aws_iam_instance_profile.app.name
    error_message = "máy mang instance profile của aws_iam_role.app"
  }

  assert {
    condition     = aws_iam_role_policy_attachment.ssm.role == aws_iam_role.app.name && aws_iam_role_policy_attachment.ssm.policy_arn == "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
    error_message = "role của máy cần AmazonSSMManagedInstanceCore để SSM quản lý"
  }

  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role_policy.bundle.policy).Statement : flatten([s.Action]) == ["s3:GetObject"] && flatten([s.Resource]) == ["${aws_s3_bucket.bundle.arn}/*"]])
    error_message = "role của máy chỉ đọc đối tượng trong bucket bundle"
  }

  assert {
    condition     = aws_s3_bucket.bundle.force_destroy && strcontains(aws_s3_bucket.bundle.bucket, var.run_id)
    error_message = "bucket bundle mang run_id và force_destroy, để destroy xoá được cả bundle"
  }

  assert {
    condition     = aws_s3_bucket_public_access_block.bundle.block_public_acls && aws_s3_bucket_public_access_block.bundle.block_public_policy && aws_s3_bucket_public_access_block.bundle.ignore_public_acls && aws_s3_bucket_public_access_block.bundle.restrict_public_buckets
    error_message = "chặn mọi truy cập public vào bucket bundle"
  }
}
