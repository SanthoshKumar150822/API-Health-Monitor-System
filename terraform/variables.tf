variable "alert_email" {
  description = "Email for SNS alerts"
  type        = string
}

variable "docker_image" {
  description = "Docker Hub image for FastAPI"
  type        = string
  default     = "psanthoshkumar150822/api-health-monitor:latest"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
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

