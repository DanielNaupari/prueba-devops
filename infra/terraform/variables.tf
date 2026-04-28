variable "aws_region" {
  type        = string
  description = "Región AWS"
}

variable "project_name" {
  type        = string
  description = "Nombre corto del proyecto (prefijo de recursos)"
}

variable "environment" {
  type        = string
  description = "Entorno lógico (staging, production, etc.)"
}

variable "container_image" {
  type        = string
  description = "URI de imagen (ECR o registro compatible), ej. 123456789012.dkr.ecr.us-east-1.amazonaws.com/devops-ms:v1.0.0"
}

variable "desired_count" {
  type        = number
  description = "Número de tareas Fargate (mínimo 2 para balanceo)"
  default     = 2
}

variable "jwt_secret" {
  type        = string
  sensitive   = true
  description = "Secreto HS256 para validar JWT (definir solo en terraform.tfvars local o CI, nunca en el repo)"
}

variable "enable_waf" {
  type        = bool
  description = "Asociar AWS WAF Web ACL regional al ALB (ACL debe existir con arn en var.waf_web_acl_arn)"
  default     = false
}

variable "waf_web_acl_arn" {
  type        = string
  description = "ARN de Web ACL regional existente (solo si enable_waf = true)"
  default     = ""
}

variable "cpu" {
  type    = number
  default = 256
}

variable "memory" {
  type    = number
  default = 512
}
