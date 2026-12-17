variable "region"      { default = "us-east-2" }
variable "name_prefix" { default = "ytaudit" }
variable "db_password" {
  description = "Master password for RDS (pass via TF_VAR_db_password; never commit)."
  type        = string
  sensitive   = true
}
variable "allowed_cidr" {
  description = "CIDR allowed to reach Postgres (e.g. your IP/32) for running analysis."
  type        = string
}
