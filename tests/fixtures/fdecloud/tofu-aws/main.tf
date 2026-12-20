terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.12.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

variable "run_id" {
  type = string
}

resource "aws_s3_bucket" "bundle" {
  bucket = "fde-bundle-${var.run_id}"

  tags = {
    "fde-run" = var.run_id
  }
}

output "bucket" {
  value = aws_s3_bucket.bundle.bucket
}
