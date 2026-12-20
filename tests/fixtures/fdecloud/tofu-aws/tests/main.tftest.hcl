mock_provider "aws" {}

variables {
  run_id = "test123"
}

run "bucket_tagged" {
  command = apply

  assert {
    condition     = aws_s3_bucket.bundle.tags["fde-run"] == "test123"
    error_message = "Bucket phải mang tag fde-run"
  }
}
