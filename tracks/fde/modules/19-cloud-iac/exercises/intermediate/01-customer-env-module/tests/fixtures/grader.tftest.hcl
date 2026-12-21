mock_provider "aws" {}

run "acme" {
  command = apply

  variables {
    customer = "acme"
  }

  assert {
    condition     = output.bucket == "acme-quillo-docs" && output.role_name == "acme-quillo-app"
    error_message = "tên bucket và role phải theo khách: <customer>-quillo-docs, <customer>-quillo-app"
  }

  assert {
    condition     = alltrue([for s in jsondecode(output.policy_json).Statement : alltrue([for r in flatten([s.Resource]) : contains([aws_s3_bucket.docs.arn, "${aws_s3_bucket.docs.arn}/quillo/*", aws_kms_key.docs.arn], r)])])
    error_message = "policy chỉ được trỏ bucket, tiền tố quillo/ và khoá KMS do chính module này tạo"
  }

  assert {
    condition     = jsondecode(aws_iam_role_policy.app.policy) == jsondecode(output.policy_json) && aws_iam_role_policy.app.role == aws_iam_role.app.id
    error_message = "aws_iam_role_policy.app phải gắn vào aws_iam_role.app và mang đúng policy của output policy_json"
  }

  assert {
    condition     = !strcontains(output.policy_json, "beta")
    error_message = "policy của acme không được nhắc tới beta"
  }

  assert {
    condition     = !strcontains(output.policy_json, "\"*\"") && !strcontains(output.policy_json, "s3:*") && !strcontains(output.policy_json, "kms:*")
    error_message = "policy không dùng wildcard toàn phần"
  }
}

run "beta" {
  command = apply

  variables {
    customer = "beta"
  }

  assert {
    condition     = output.bucket == "beta-quillo-docs" && !strcontains(output.policy_json, "acme")
    error_message = "module dùng lại cho beta không được mang gì của acme"
  }
}

run "bad_customer_name" {
  command = plan

  variables {
    customer = "Acme Corp"
  }

  expect_failures = [var.customer]
}
