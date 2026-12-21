data "aws_ssm_parameter" "gpu_ami" {
  name = "/aws/service/deeplearning/ami/x86_64/base-oss-nvidia-driver-gpu-ubuntu-22.04/latest/ami-id"
}

resource "aws_security_group" "gpu" {
  name        = "fde-c3-${var.run_id}"
  description = "No ingress, managed via SSM"

  egress {
    description = "Pull image and model over HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_role" "gpu" {
  name = "fde-c3-gpu-${var.run_id}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.gpu.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "gpu" {
  name = "fde-c3-gpu-${var.run_id}"
  role = aws_iam_role.gpu.name
}

resource "aws_instance" "gpu" {
  ami                                  = data.aws_ssm_parameter.gpu_ami.value
  instance_type                        = "g4dn.xlarge"
  vpc_security_group_ids               = [aws_security_group.gpu.id]
  iam_instance_profile                 = aws_iam_instance_profile.gpu.name
  instance_initiated_shutdown_behavior = "terminate"
  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    ttl_minutes = var.ttl_minutes
  })

  instance_market_options {
    market_type = "spot"

    spot_options {
      max_price                      = tostring(var.max_price_usd)
      spot_instance_type             = "one-time"
      instance_interruption_behavior = "terminate"
    }
  }

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size = 100
    volume_type = "gp3"
    encrypted   = true
  }

  tags = { Name = "fde-c3-gpu-${var.run_id}" }
}

output "instance_id" {
  value = aws_instance.gpu.id
}
