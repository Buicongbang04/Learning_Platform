variable "region" {
  type    = string
  default = "us-east-1"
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
  default = 10

  validation {
    condition     = var.limit_usd > 0 && var.limit_usd <= 10
    error_message = "limit_usd: trong (0, 10] USD, trần của lab C3."
  }
}

variable "alert_email" {
  type = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alert_email))
    error_message = "alert_email: một địa chỉ email, đặt qua TF_VAR_alert_email (FDE_CLOUD_ALERT_EMAIL), không ghi trong tệp."
  }
}
