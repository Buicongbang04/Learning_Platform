variable "region" {
  type    = string
  default = "us-east-1"
}

variable "profile" {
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

variable "limit_usd" {
  type    = number
  default = 5

  validation {
    condition     = var.limit_usd > 0 && var.limit_usd <= 5
    error_message = "limit_usd: trong (0, 5] USD, trần của lab C1."
  }
}

variable "alert_email" {
  type = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "alert_email: một địa chỉ email, đặt qua TF_VAR_alert_email (FDE_CLOUD_ALERT_EMAIL), không ghi trong tệp."
  }
}
