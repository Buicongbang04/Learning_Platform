locals {
  tags = merge(var.tags, { customer = var.customer })
}

resource "aws_s3_bucket" "docs" {
  bucket = "${var.customer}-quillo-docs"
  tags   = local.tags
}

resource "aws_kms_key" "docs" {
  description         = "Khoá dữ liệu quillo của ${var.customer}"
  enable_key_rotation = true
  tags                = local.tags
}

resource "aws_kms_alias" "docs" {
  name          = "alias/${var.customer}-quillo"
  target_key_id = aws_kms_key.docs.key_id
}

resource "aws_iam_role" "app" {
  name = "${var.customer}-quillo-app"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = local.tags
}

locals {
  policy_json = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ListOwnBucket"
        Effect   = "Allow"
        Action   = "s3:ListBucket"
        Resource = aws_s3_bucket.docs.arn
      },
      {
        Sid      = "ReadWriteOwnPrefix"
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:PutObject"]
        Resource = "${aws_s3_bucket.docs.arn}/quillo/*"
      },
      {
        Sid      = "UseOwnKey"
        Effect   = "Allow"
        Action   = ["kms:Decrypt", "kms:GenerateDataKey"]
        Resource = aws_kms_key.docs.arn
      },
    ]
  })
}

resource "aws_iam_role_policy" "app" {
  name   = "${var.customer}-quillo-app"
  role   = aws_iam_role.app.id
  policy = local.policy_json
}

output "bucket" {
  value = aws_s3_bucket.docs.bucket
}

output "key_arn" {
  value = aws_kms_key.docs.arn
}

output "role_name" {
  value = aws_iam_role.app.name
}

output "policy_json" {
  value = local.policy_json
}
