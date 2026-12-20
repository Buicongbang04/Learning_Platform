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
