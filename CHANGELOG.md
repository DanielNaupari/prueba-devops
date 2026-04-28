# Changelog

Todos los cambios notables se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/), y el versionado [SemVer](https://semver.org/lang/es/).

## [0.1.0] - 2026-04-27

### Añadido

- Microservicio **FastAPI** con `POST /DevOps` y validación Pydantic.
- Autenticación por **API Key** (`hmac.compare_digest`) y **JWT** (`jti`, `exp`, HS256).
- `GET /health` para balanceadores.
- Respuesta `ERROR` en métodos no permitidos sobre `/DevOps`.
- **Docker** + **Compose** con **Nginx** y dos réplicas de la app.
- **Terraform**: ECS Fargate, ALB, autoescalado CPU (mínimo 2 tareas), WAF opcional.
- **GitHub Actions**: CI (pytest, ruff, Docker, terraform validate) y workflow de despliegue.
- Documentación README, CONTRIBUTING, `openapi.yaml`, ejemplo `terraform.tfvars.example`.

[0.1.0]: https://github.com/<tu-org>/<tu-repo>/releases/tag/v0.1.0
