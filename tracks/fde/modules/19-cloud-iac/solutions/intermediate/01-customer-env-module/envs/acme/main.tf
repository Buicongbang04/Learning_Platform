terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.12.0"
    }
  }

  backend "s3" {
    bucket       = "fde-vendor-tfstate"
    key          = "customers/acme/terraform.tfstate"
    region       = "ap-southeast-1"
    use_lockfile = true
  }
}

provider "aws" {
  region  = "ap-southeast-1"
  profile = "fde-acme-deploy"
}

module "env" {
  source   = "../../modules/customer-env"
  customer = "acme"
  tags     = { owner = "fde", environment = "prod" }
}

output "bucket" {
  value = module.env.bucket
}
