data "aws_caller_identity" "vendor" {
  provider = aws.vendor
}

resource "aws_iam_role" "deployer" {
  provider = aws.vendor
  name     = "fde-c1-deployer-${var.run_id}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::${data.aws_caller_identity.vendor.account_id}:root" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_policy" "boundary" {
  provider = aws.customer
  name     = "vnd-boundary-${var.run_id}"
  policy   = file("${path.module}/boundary.json")
}

resource "aws_iam_role" "vendor_access" {
  provider             = aws.customer
  name                 = "vnd-access-${var.run_id}"
  max_session_duration = 3600
  permissions_boundary = aws_iam_policy.boundary.arn
  assume_role_policy = templatefile("${path.module}/trust_policy.json", {
    vendor_role_arn = aws_iam_role.deployer.arn
    external_id     = var.external_id
  })
}

resource "aws_iam_role_policy" "deployer_assume" {
  provider = aws.vendor
  name     = "assume-customer"
  role     = aws_iam_role.deployer.id
  policy = templatefile("${path.module}/vendor_assume.json", {
    customer_role_arn = aws_iam_role.vendor_access.arn
  })
}

output "customer_role_arn" {
  value = aws_iam_role.vendor_access.arn
}

output "deployer_role_arn" {
  value = aws_iam_role.deployer.arn
}
