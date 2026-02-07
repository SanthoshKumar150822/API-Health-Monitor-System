variable "vpc_id" {}
variable "public_subnets" {}
variable "private_subnets" {}


variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
}


variable "docker_image" {
  description = "Docker image for FastAPI API"
  type        = string
  default     = "psanthoshkumar150822/api-health-monitor:v1"
}
