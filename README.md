# Microservicio DevOps (`POST /DevOps`)

## Stack

| Componente   | Elección                          |
|-------------|-------------------------------------|
| Lenguaje    | **Python 3.11+** (CI en 3.12/3.13) |
| Framework   | **FastAPI**                         |
| Servidor    | **Uvicorn** (ASGI)                 |
| Validación  | **Pydantic v2**                     |
| JWT         | **PyJWT** (HS256, `jti` + `exp`)   |
| IaC         | **Terraform** → **AWS** (ECS Fargate + ALB) |
| CI/CD       | **GitHub Actions**                  |

## ¿Para qué sirve cada archivo?

| Archivo / carpeta | Para qué sirve |
|-------------------|----------------|
| **README.md** (este) | Descripción del proyecto, stack, instrucciones para evaluadores, cURL, arquitectura y CI/CD. |
| [**CONTRIBUTING.md**](CONTRIBUTING.md) | Cómo preparar el entorno local, comandos (tests, lint, Docker, Terraform) y convenciones para quien quiera contribuir o reproducir el desarrollo. |
| [**CHANGELOG.md**](CHANGELOG.md) | Historial de versiones y cambios notables (útil junto a tags `v*` y releases para “despliegue por versiones”). |
| [**openapi.yaml**](openapi.yaml) | Contrato OpenAPI del API (alineado con FastAPI); se puede regenerar con `scripts/export_openapi.py`. |
| [**pyproject.toml**](pyproject.toml) | Dependencias del proyecto, herramientas (Ruff, pytest, mypy) y metadatos del paquete Python. |
| **`src/devops_app/`** | Código del microservicio (FastAPI). |
| **`tests/`** | Pruebas automatizadas (pytest). |
| [**Dockerfile**](Dockerfile) | Imagen de producción de la app (Uvicorn). |
| [**docker-compose.yml**](docker-compose.yml) | Orquestación local: Nginx + dos réplicas de la app. |
| **`nginx/nginx.conf`** | Configuración del balanceador local frente a las dos instancias. |
| **`infra/terraform/`** | Infraestructura como código (AWS ECS + ALB); detalle en [`infra/README.md`](infra/README.md). |
| **`infra/terraform/terraform.tfvars.example`** | Plantilla de variables Terraform (sin secretos reales); copia a `terraform.tfvars` (no versionado). |
| **`.github/workflows/`** | Pipelines de CI y despliegue en GitHub Actions. |
| [**docs/architecture.md**](docs/architecture.md) | Vista de arquitectura local vs AWS (complemento al diagrama del README). |

Ejecución local rápida:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export JWT_SECRET="tu-secreto-largo-para-firmar-jwt"
uvicorn devops_app.main:app --reload --app-dir src
```

Con balanceador y **dos réplicas** (Nginx → dos contenedores):

```bash
export JWT_SECRET="tu-secreto-largo-para-firmar-jwt"
docker compose up --build
```

La API queda en `http://localhost:8080` (Nginx en 8080 → `app1` / `app2`).

## Para el evaluador (~5 minutos)

1. Sustituye **`${HOST}`** por la URL pública del balanceador (p. ej. DNS del ALB que devuelve Terraform en `alb_dns_name`, o `http://localhost:8080` en local con Compose).
2. Genera un **JWT único por petición** firmado con el mismo secreto que usa el despliegue (`JWT_SECRET` en contenedor / variable `jwt_secret` en Terraform). Claims obligatorios: **`jti`** (string único) y **`exp`** (epoch futuro). Algoritmo: **HS256**.

Ejemplo de generación (requiere `PyJWT` instalado):

```bash
export JWT_SECRET='mismo-secreto-que-el-servicio'
export JWT=$(python -c "import os, time, uuid, jwt; print(jwt.encode({'jti': str(uuid.uuid4()), 'exp': int(time.time())+300}, os.environ['JWT_SECRET'], algorithm='HS256'))")
```

3. Ejecuta el cURL (equivalente al del enunciado):

```bash
curl -X POST \
  -H "X-Parse-REST-API-Key: 2f5ae96c-b558-4c7b-a590-a501ae1c3f6c" \
  -H "X-JWT-KWY: ${JWT}" \
  -H "Content-Type: application/json" \
  -d '{ "message": "This is a test", "to": "Juan Perez", "from": "Rita Asturia", "timeToLifeSec": 45 }' \
  "https://${HOST}/DevOps"
```

En local sin TLS:

```bash
curl -X POST \
  -H "X-Parse-REST-API-Key: 2f5ae96c-b558-4c7b-a590-a501ae1c3f6c" \
  -H "X-JWT-KWY: ${JWT}" \
  -H "Content-Type: application/json" \
  -d '{ "message": "This is a test", "to": "Juan Perez", "from": "Rita Asturia", "timeToLifeSec": 45 }' \
  "http://localhost:8080/DevOps"
```

**Respuesta esperada (200):**

```json
{"message":"Hello Juan Perez your message will be sent"}
```

**Otros métodos HTTP sobre `/DevOps`:** cuerpo textual `ERROR` (HTTP 405).

**`/health`:** JSON `{"status":"ok"}` sin API Key — usado por el target group del ALB / healthchecks de Docker.

## Tabla de headers y métodos (`/DevOps`)

| Condición | Resultado |
|-----------|-----------|
| `POST` + API Key correcta + JWT válido (`X-JWT-KWY` o `X-JWT-KEY`) + JSON válido | `200` + cuerpo JSON de negocio |
| API Key incorrecta o ausente | `401` |
| JWT incorrecto / ausente / sin `jti` o `exp` | `401` |
| JSON inválido (Pydantic) | `422` |
| `GET`, `PUT`, `DELETE`, … sobre `/DevOps` | `405` + cuerpo `ERROR` |

## JWT (operación)

- **Algoritmo:** HS256.
- **Claims mínimos:** `jti` (único por transacción), `exp`.
- **Secreto:** variable de entorno `JWT_SECRET` (local/Compose) o `jwt_secret` en `terraform.tfvars` **no versionado**. En producción preferible **AWS Secrets Manager** o **SSM Parameter Store** leídos en despliegue (sin commitear valores).
- **Rotación:** al rotar el secreto, emitir JWT solo con el secreto vigente; documentar ventana de doble secreto si aplica.

## Versionado de API

- La versión actual es **v1 implícita** en la ruta `/DevOps` (compatible con el cURL del enunciado).
- Evoluciones futuras podrían publicarse como `/v2/DevOps` o mediante cabecera `Accept-Version` sin romper clientes existentes.

## Arquitectura (despliegue AWS)

```mermaid
flowchart LR
  Client[Cliente]
  ALB[ALB]
  TG[TargetGroup]
  T1[Tarea_Fargate_1]
  T2[Tarea_Fargate_2]
  Client --> ALB
  ALB --> TG
  TG --> T1
  TG --> T2
```

Opcional: asociar **AWS WAF** al ALB (`enable_waf` / `waf_web_acl_arn` en Terraform) y/o **throttling** en API Gateway si añades una capa delantera. En local, **Nginx** actúa como reverse proxy frente a dos instancias de la app.

## OpenAPI

- Especificación generada desde FastAPI: [`openapi.yaml`](openapi.yaml) (regenerar con `python scripts/export_openapi.py`).
- Documentación interactiva: `/docs` y `/redoc` si `DOCS_ENABLED=true` (por defecto en desarrollo; desactivado en imagen Docker).

## Infraestructura y credenciales

Ver [`infra/README.md`](infra/README.md) y [`terraform.tfvars.example`](infra/terraform/terraform.tfvars.example). **No** subas `terraform.tfvars` con secretos: cópialo desde el ejemplo y añádelo a `.gitignore` (ya incluido).

## CI/CD

- **CI:** `.github/workflows/ci.yml` — Ruff, pytest, cobertura, `terraform validate`, build Docker.
- **Deploy:** `.github/workflows/deploy.yml` — `terraform apply` en `master`, tags `v*` y `workflow_dispatch` (requiere OIDC/secretos AWS configurados).

### Secretos y variables de GitHub (despliegue)

| Tipo   | Nombre                      | Uso |
|--------|-----------------------------|-----|
| Secret | `AWS_ROLE_ARN`              | Rol IAM para OIDC (`sts:AssumeRoleWithWebIdentity`). |
| Secret | `TF_VAR_JWT_SECRET`         | Mapea a `TF_VAR_jwt_secret` (secreto HS256 del JWT). |
| Secret | `TF_VAR_CONTAINER_IMAGE`    | URI de imagen en ECR (o registro compatible). |
| Variable (opc.) | `AWS_REGION`         | Región; si vacía se usa `us-east-1` en el workflow. |
| Variable (opc.) | `TF_VAR_PROJECT_NAME` | Prefijo de recursos; por defecto `devops-ms`. |
| Variable (opc.) | `TF_VAR_ENVIRONMENT`  | Etiqueta de entorno; por defecto `production`. |

Entorno de despliegue protegido: `production` (ajusta reglas en GitHub → Environments).

## Licencia

Uso educativo / entrega de prueba técnica salvo que se indique lo contrario.
