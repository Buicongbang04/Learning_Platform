terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.12.0"
    }
  }
}

provider "aws" {
  alias                       = "vendor"
  region                      = "us-east-1"
  access_key                  = var.vendor_account_id
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
}

provider "aws" {
  alias                       = "customer"
  region                      = "us-east-1"
  access_key                  = var.customer_account_id
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_requesting_account_id  = true
}
