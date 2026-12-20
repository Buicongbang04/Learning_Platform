variable "prefix" {
  type    = string
  default = "acme"
}

variable "boundary_arn" {
  type    = string
  default = "arn:aws:iam::222222222222:policy/vnd-boundary"
}
