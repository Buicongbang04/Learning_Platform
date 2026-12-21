terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.12.0"
    }
  }
}

provider "aws" {
  alias   = "vendor"
  region  = var.region
  profile = var.vendor_profile

  default_tags {
    tags = var.tags
  }
}

provider "aws" {
  alias   = "customer"
  region  = var.region
  profile = var.customer_profile

  default_tags {
    tags = var.tags
  }
}
