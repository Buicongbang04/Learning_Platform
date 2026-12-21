resource "aws_iam_role" "app" {
  name = "${var.prefix}-quillo-app"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "app" {
  name   = "quillo-app"
  role   = aws_iam_role.app.id
  policy = file("${path.module}/app-policy.json")
}
