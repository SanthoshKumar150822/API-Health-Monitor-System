# =========================
# Compute / EC2 / ASG / ALB Outputs
# =========================

# EC2 Security Group ID
output "ec2_sg_id" {
  description = "Security Group ID for EC2 instances"
  value       = module.compute.ec2_sg_id
}

# ALB Security Group ID
output "alb_sg_id" {
  description = "Security Group ID for ALB"
  value       = module.compute.alb_sg_id
}

# Auto Scaling Group Name
output "asg_name" {
  description = "Auto Scaling Group Name for EC2 instances"
  value       = module.compute.asg_name
}

# If ALB is implemented in future
output "alb_arn" {
  description = "ARN of the Application Load Balancer"
  value       = try(module.compute.alb_arn, "ALB not implemented")
}

output "alb_dns_name" {
  description = "DNS Name of the Application Load Balancer"
  value       = try(module.compute.alb_dns_name, "ALB not implemented")
}

# =========================
# Database / RDS Outputs
# =========================

# RDS Endpoint
output "db_endpoint" {
  description = "PostgreSQL RDS endpoint"
  value       = module.database.db_endpoint
}

# RDS Security Group ID
output "rds_sg_id" {
  description = "Security Group ID for RDS"
  value       = module.database.rds_sg_id
}

# =========================
# Networking Outputs
# =========================

output "vpc_id" {
  description = "VPC ID"
  value       = module.networking.vpc_id
}

output "public_route_table_id" {
  description = "Public Route Table ID"
  value       = module.networking.public_route_table_id
}

output "private_route_table_id" {
  description = "Private Route Table ID"
  value       = module.networking.private_route_table_id
}

output "nat_gateway_id" {
  description = "NAT Gateway ID"
  value       = module.networking.nat_gateway_id
}

# =========================
# Secrets Manager Output (optional)
# =========================

output "db_secret_arn" {
  description = "ARN of Secrets Manager storing DB credentials"
  value       = aws_secretsmanager_secret.db_secret.arn
}
