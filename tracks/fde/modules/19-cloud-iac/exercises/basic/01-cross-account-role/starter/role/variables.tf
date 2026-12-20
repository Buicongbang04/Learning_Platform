variable "prefix" {
  type = string
}

variable "vendor_account_id" {
  type = string
}

variable "customer_account_id" {
  type = string
}

variable "external_id" {
  type      = string
  sensitive = true
}
