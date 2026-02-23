# =========================
# Fetch DB credentials
# =========================
data "aws_secretsmanager_secret_version" "db" {
  secret_id = var.db_secret_arn
}

locals {
  db_creds = jsondecode(data.aws_secretsmanager_secret_version.db.secret_string)
}

# =========================
# DB Subnet Group (Private)
# =========================
resource "aws_db_subnet_group" "this" {
  name       = "api-db-subnet-group"
  subnet_ids = var.private_subnets
}

# =========================
# RDS Security Group
# =========================
resource "aws_security_group" "rds_sg" {
  name   = "rds-postgres-sg"
  vpc_id = var.vpc_id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [var.ec2_sg_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# =========================
# RDS PostgreSQL
# =========================
resource "aws_db_instance" "postgres" {
  engine                  = "postgres"
  engine_version          = "15"
  instance_class          = "db.t3.micro"
  allocated_storage       = 20

  db_name  = "appdb"
  username = local.db_creds.username
  password = local.db_creds.password

  multi_az                = true
  backup_retention_period = 7
  storage_encrypted       = true

  db_subnet_group_name   = aws_db_subnet_group.this.name
  vpc_security_group_ids = [aws_security_group.rds_sg.id]

  skip_final_snapshot = true
}
