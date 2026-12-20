variable "project" {
  type = string
}

variable "region" {
  type    = string
  default = "us-central1"
}

variable "run_id" {
  type    = string
  default = "local"
}

variable "tags" {
  type    = map(string)
  default = {}
}

variable "billing_account" {
  type = string

  validation {
    condition     = can(regex("^[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}$", var.billing_account))
    error_message = "billing_account: dạng XXXXXX-XXXXXX-XXXXXX, đặt qua TF_VAR_billing_account."
  }
}

variable "limit_usd" {
  type    = number
  default = 5

  validation {
    condition     = var.limit_usd > 0 && var.limit_usd <= 5
    error_message = "limit_usd: trong (0, 5] USD, trần của lab C2."
  }
}

variable "alert_email" {
  type = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "alert_email: một địa chỉ email, đặt qua TF_VAR_alert_email, không ghi trong tệp."
  }
}
