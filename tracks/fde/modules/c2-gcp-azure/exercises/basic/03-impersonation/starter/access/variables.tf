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

variable "vendor_sa_email" {
  type = string

  validation {
    condition     = can(regex("^[a-z0-9-]+@[a-z0-9-]+\\.iam\\.gserviceaccount\\.com$", var.vendor_sa_email))
    error_message = "vendor_sa_email: email của service account bên nhà cung cấp."
  }
}
