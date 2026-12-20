resource "aws_iam_role" "vendor_access" {
  provider = aws.customer
  name     = "${var.prefix}-vendor-access"
  assume_role_policy = templatefile("${path.module}/trust_policy.json", {
    vendor_account_id = var.vendor_account_id
    external_id       = var.external_id
  })
}

output "role_arn" {
  value = aws_iam_role.vendor_access.arn
}
