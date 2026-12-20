variable "region" {
  type    = string
  default = "us-east-1"
}

variable "vendor_profile" {
  type    = string
  default = "fde-vendor"
}

variable "customer_profile" {
  type    = string
  default = "fde-customer"
}

variable "run_id" {
  type    = string
  default = "local"
}

variable "tags" {
  type    = map(string)
  default = {}
}

variable "external_id" {
  type = string
}
