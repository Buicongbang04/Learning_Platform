mock_provider "aws" {}

run "role_fits_customer_policy" {
  command = apply

  assert {
    condition     = aws_iam_role.app.permissions_boundary == "arn:aws:iam::222222222222:policy/vnd-boundary"
    error_message = "role ứng dụng chưa mang đúng permissions boundary mà role triển khai bị buộc phải gắn"
  }

  assert {
    condition     = startswith(aws_iam_role.app.name, "vnd-")
    error_message = "tên role nằm ngoài phạm vi role triển khai được tạo"
  }

  assert {
    condition     = jsondecode(aws_iam_role_policy.app.policy) == jsondecode(file("app-policy.json"))
    error_message = "policy inline phải lấy từ app-policy.json"
  }
}
