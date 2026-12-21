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

run "trust_policy_from_template" {
  command = apply

  assert {
    condition = jsondecode(aws_iam_role.vendor_access.assume_role_policy) == jsondecode(templatefile("${path.module}/trust_policy.json", {
      vendor_account_id = var.vendor_account_id
      external_id       = var.external_id
    }))
    error_message = "assume_role_policy phải đúng là trust_policy.json sau khi điền vendor_account_id và external_id"
  }

  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role.vendor_access.assume_role_policy).Statement : strcontains(jsonencode(s.Principal), "111111111111")])
    error_message = "Principal của mọi statement phải trỏ account nhà cung cấp 111111111111"
  }

  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role.vendor_access.assume_role_policy).Statement : flatten([s.Action]) == ["sts:AssumeRole"]])
    error_message = "trust policy chỉ cho đúng sts:AssumeRole"
  }
}
