mock_provider "aws" {
  alias = "vendor"
}

mock_provider "aws" {
  alias = "customer"
  mock_resource "aws_iam_role" {
    defaults = {
      arn = "arn:aws:iam::222222222222:role/mocked"
    }
  }
}

variables {
  prefix              = "acme"
  vendor_account_id   = "111111111111"
  customer_account_id = "222222222222"
  external_id         = "ext-123"
}

run "role_in_customer_account" {
  command = apply

  assert {
    condition     = aws_iam_role.vendor_access.name == "acme-vendor-access"
    error_message = "role phải tên <prefix>-vendor-access"
  }

  assert {
    condition     = strcontains(output.role_arn, "222222222222")
    error_message = "role phải nằm trong account khách (provider aws.customer)"
  }

  assert {
    condition     = jsondecode(aws_iam_role.vendor_access.assume_role_policy).Statement[0].Condition.StringEquals["sts:ExternalId"] == "ext-123"
    error_message = "trust policy phải đòi đúng ExternalId"
  }
}
