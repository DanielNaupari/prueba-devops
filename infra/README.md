# Infraestructura (Terraform, AWS)

Despliegue orientado a **ECS Fargate** detrás de un **Application Load Balancer** con al menos **dos tareas** y comprobación de salud en **`/health`**. Autoescalado por CPU (objetivo 60 %, mínimo 2 tareas).

## Prerrequisitos

1. Cuenta AWS y credenciales (`AWS_PROFILE` o variables de entorno).
2. Imagen del contenedor en **ECR** (u otro registro accesible desde la cuenta). Construye y publica la imagen antes del primer `apply` (por ejemplo desde GitHub Actions o `docker push`).
3. Copia de variables:

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edita `terraform.tfvars` con valores reales. **No** subas `terraform.tfvars` al repositorio.

### Variables sensibles

- `jwt_secret` — misma clave que uses al generar los JWT de prueba (`TF_VAR_jwt_secret` en CI o entrada en GitHub Secrets).

## WAF y rate limiting

- **WAF:** si ya tienes una **Web ACL regional** (WAFv2), puedes asociarla al ALB con `enable_waf = true` y `waf_web_acl_arn = "arn:aws:wafv2:..."`.
- **Throttling:** API Gateway delante del ALB o reglas WAF (rate-based) son el lugar habitual; este módulo deja el ALB expuesto en el puerto 80 para simplificar la demo.

## Backend remoto de estado (recomendado en equipo)

Descomenta y configura el bloque `backend "s3"` en `versions.tf` (bucket, key, DynamoDB para lock). Nunca commitees estado local con secretos.

## Salidas útiles

Tras `terraform apply`:

- `alb_dns_name` — usar como `${HOST}` en el cURL (con `http://` o HTTPS si añades certificado/ACM).
- `alb_url` — URL completa de prueba.

## OIDC desde GitHub Actions

Configura un rol IAM de confianza para `token.actions.githubusercontent.com` y permisos para ECS, ECR, ELB, IAM de paso de roles, etc. El workflow `.github/workflows/deploy.yml` usa `aws-actions/configure-aws-credentials` con `role-to-assume` desde el secreto `AWS_ROLE_ARN`.
