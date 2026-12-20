resource "aws_s3_bucket" "model" {
  bucket        = "fde-c3-model-${var.run_id}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "model" {
  bucket                  = aws_s3_bucket.model.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_iam_role_policy" "read_model" {
  name = "read-model"
  role = aws_iam_role.gpu.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "ReadModel"
      Effect   = "Allow"
      Action   = "s3:GetObject"
      Resource = "${aws_s3_bucket.model.arn}/*"
    }]
  })
}

output "model_bucket" {
  value = aws_s3_bucket.model.bucket
}
