# RDS Security Group ID
output "rds_sg_id" {
  value = aws_security_group.rds_sg.id
}

# RDS Endpoint
output "db_endpoint" {
  value = aws_db_instance.postgres.address
}


