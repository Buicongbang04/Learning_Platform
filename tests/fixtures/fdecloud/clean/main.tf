variable "client_secret" {
  type      = string
  sensitive = true
}

resource "tls_private_key" "deploy" {
  algorithm = "ED25519"
}

locals {
  vendor_role = "arn:aws:iam::111122223333:role/fde-vendor-deployer"
  bundle_hash = "3f79bb7b435b05321651daefd374cdc681dc06faa65e374e38337b88ca046dea"
  sp_secret   = var.client_secret
}

output "deploy_public_key" {
  value = tls_private_key.deploy.public_key_openssh
}

output "deploy_private_key" {
  value     = tls_private_key.deploy.private_key_pem
  sensitive = true
}

resource "aws_secretsmanager_secret" "db" {
  name = "fde/db-password"
}

output "db_secret_arn" {
  value = aws_secretsmanager_secret.db.arn
}

output "db_password_secret" {
  value = aws_secretsmanager_secret.db.name
}

output "client_secret_name" {
  value = local.vendor_role
}
