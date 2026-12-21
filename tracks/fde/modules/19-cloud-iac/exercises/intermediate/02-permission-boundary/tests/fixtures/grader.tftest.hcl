mock_provider "aws" {}

run "role_fits_customer_policy" {
  command = apply

  assert {
    condition     = aws_iam_role.app.permissions_boundary == "arn:aws:iam::222222222222:policy/vnd-boundary"
    error_message = "role ứng dụng chưa mang đúng permissions boundary mà role triển khai bị buộc phải gắn"
  }

  assert {
    condition     = startswith(aws_iam_role.app.name, "vnd-") && strcontains(aws_iam_role.app.name, var.prefix)
    error_message = "tên role phải nằm trong phạm vi vnd-* mà role triển khai được tạo, và mang var.prefix"
  }

  assert {
    condition     = jsondecode(aws_iam_role_policy.app.policy) == jsondecode(file("app-policy.json"))
    error_message = "policy inline phải lấy từ app-policy.json"
  }
}
