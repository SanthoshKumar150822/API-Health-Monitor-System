# EC2 Security Group ID
output "ec2_sg_id" {
  description = "Security Group ID for EC2 instances"
  value       = aws_security_group.ec2_sg.id
}

# ALB Security Group ID
output "alb_sg_id" {
  description = "Security Group ID for ALB"
  value       = aws_security_group.alb_sg.id
}

# Auto Scaling Group Name
output "asg_name" {
  description = "Auto Scaling Group Name for EC2 instances"
  value       = aws_autoscaling_group.this.name
}

# Optional: ALB (if added in future)
output "alb_arn" {
  description = "ARN of the Application Load Balancer"
  value       = aws_lb.this.arn
 }
output "alb_dns_name" {
  description = "DNS Name of the Application Load Balancer"
  value       = aws_lb.this.dns_name
}


output "alb_target_group_arn" {
  description = "ARN of ALB Target Group"
  value       = aws_lb_target_group.this.arn
}

output "alb_listener_arn" {
  description = "ARN of ALB Listener"
  value       = aws_lb_listener.this.arn
}
