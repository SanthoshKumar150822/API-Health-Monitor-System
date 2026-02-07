# =========================
# Networking
# =========================
module "networking" {
  source = "./modules/networking"
}

# =========================
# Secrets Manager (DB creds)
# =========================
resource "aws_secretsmanager_secret" "db_secret" {
  name = "api-health-monitor-db-credentials"
}

variable "db_username" {
  type        = string
  description = "Database username"
}

variable "db_password" {
  type        = string
  description = "Database password"
  sensitive   = true
}

resource "aws_secretsmanager_secret_version" "db_secret_value" {
  secret_id = aws_secretsmanager_secret.db_secret.id

  secret_string = jsonencode({
    username = var.db_username
    password = var.db_password
  })
}

# =========================
# Compute + ALB
# =========================
module "compute" {
  source          = "./modules/compute"
  vpc_id          = module.networking.vpc_id
  public_subnets  = module.networking.public_subnets
  private_subnets = module.networking.private_subnets
}

# =========================
# Database (RDS PostgreSQL)
# =========================
module "database" {
  source             = "./modules/database"
  vpc_id             = module.networking.vpc_id
  private_subnets    = module.networking.private_subnets
  ec2_sg_id          = module.compute.ec2_sg_id
  db_secret_arn      = aws_secretsmanager_secret.db_secret.arn
}

# =========================
# Notifications (SNS)
# =========================
module "notifications" {
  source      = "./modules/notifications"
  alert_email = var.alert_email
}
