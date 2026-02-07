variable "vpc_id" {
  type = string
}

variable "private_subnets" {
  type = list(string)
}

variable "ec2_sg_id" {
  type = string
}

variable "db_secret_arn" {
  type = string
}
