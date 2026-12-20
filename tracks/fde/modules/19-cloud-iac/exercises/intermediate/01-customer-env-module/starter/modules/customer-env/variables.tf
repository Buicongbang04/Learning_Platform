variable "customer" {
  type = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,20}$", var.customer))
    error_message = "customer: chữ thường, số, gạch ngang, 3–21 ký tự, bắt đầu bằng chữ."
  }
}

variable "tags" {
  type    = map(string)
  default = {}
}
