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
variable "ttl_minutes" {
  type    = number
  default = 60

  validation {
    condition     = var.ttl_minutes >= 5 && var.ttl_minutes <= 120 && floor(var.ttl_minutes) == var.ttl_minutes
    error_message = "ttl_minutes: số phút nguyên từ 5 tới 120; máy GPU tự tắt sau chừng đó."
  }
}

variable "max_price_usd" {
  type    = number
  default = 0.3

  validation {
    condition     = var.max_price_usd > 0 && var.max_price_usd <= 0.4
    error_message = "max_price_usd: giá spot tối đa mỗi giờ, trong (0, 0.4] USD (thấp hơn giá on-demand 0.526)."
  }
}
