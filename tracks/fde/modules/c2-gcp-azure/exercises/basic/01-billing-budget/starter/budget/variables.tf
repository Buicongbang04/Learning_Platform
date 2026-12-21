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
