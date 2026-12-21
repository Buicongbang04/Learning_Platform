mock_provider "aws" {
  alias = "vendor"
  mock_resource "aws_iam_role" {
    defaults = {
      arn = "arn:aws:iam::111111111111:role/fde-c1-deployer-r1"
    }
  }
  mock_data "aws_caller_identity" {
    defaults = {
      account_id = "111111111111"
    }
  }
}

mock_provider "aws" {
  alias = "customer"
  mock_resource "aws_iam_role" {
    defaults = {
      arn = "arn:aws:iam::222222222222:role/vnd-access-r1"
    }
  }
  mock_resource "aws_iam_policy" {
    defaults = {
      arn = "arn:aws:iam::222222222222:policy/vnd-boundary-r1"
    }
  }
}

variables {
  external_id = "ext-c1"
  run_id      = "r1"
}

run "vendor_and_customer" {
  command = apply

  assert {
    condition     = strcontains(aws_iam_role.vendor_access.arn, "222222222222") && strcontains(aws_iam_role.deployer.arn, "111111111111")
    error_message = "role truy cập nằm ở account khách (aws.customer), role triển khai ở account nhà cung cấp (aws.vendor)"
  }

  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role.vendor_access.assume_role_policy).Statement : s.Principal.AWS == aws_iam_role.deployer.arn && flatten([s.Action]) == ["sts:AssumeRole"] && s.Condition.StringEquals["sts:ExternalId"] == var.external_id])
    error_message = "trust của role khách chỉ cho đúng role triển khai của nhà cung cấp (không phải cả account), đúng sts:AssumeRole, đòi ExternalId"
  }

  assert {
    condition     = aws_iam_role.vendor_access.permissions_boundary == aws_iam_policy.boundary.arn && aws_iam_role.vendor_access.max_session_duration <= 3600
    error_message = "role khách mang boundary của khách và phiên tối đa một giờ"
  }

  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role_policy.deployer_assume.policy).Statement : s.Effect == "Allow" && flatten([s.Action]) == ["sts:AssumeRole"] && flatten([s.Resource]) == [aws_iam_role.vendor_access.arn]]) && aws_iam_role_policy.deployer_assume.role == aws_iam_role.deployer.id
    error_message = "role triển khai của nhà cung cấp chỉ được AssumeRole vào đúng role của khách này"
  }

  assert {
    condition     = strcontains(aws_iam_role.vendor_access.name, var.run_id) && strcontains(aws_iam_role.deployer.name, var.run_id)
    error_message = "tên role chứa var.run_id"
  }
}
