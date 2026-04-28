output "alb_dns_name" {
  description = "DNS público del balanceador (usar como HOST en el cURL)"
  value       = aws_lb.this.dns_name
}

output "alb_url" {
  description = "URL HTTP del ALB"
  value       = "http://${aws_lb.this.dns_name}"
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.this.name
}

output "ecs_service_name" {
  value = aws_ecs_service.app.name
}
