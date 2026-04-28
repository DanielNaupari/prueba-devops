# Arquitectura

## Local (Docker Compose)

```text
Cliente → Nginx (puerto 8080) → [ app1:8000 , app2:8000 ]
```

- **Dos contenedores** idénticos del microservicio FastAPI.
- **Nginx** reparte tráfico (`least_conn`) y actúa como capa de entrada.
- Cada app expone `GET /health` y `POST /DevOps`.

## AWS (Terraform)

```text
Internet → ALB:80 → Target group → ECS service (Fargate, ≥2 tasks)
```

- **ALB** health check HTTP `GET /health`.
- **Auto Scaling** de ECS por CPU (mínimo 2).
- **CloudWatch Logs** por tarea.
- **WAF** opcional asociado al ARN de una Web ACL existente.

## Seguridad en el borde

- La **API Key** y el **JWT** se validan en la aplicación (cabeceras del enunciado).
- En entornos corporativos suele añadirse **API Gateway** + authorizer o **WAF** delante del ALB.
