# Contribuir y desarrollo local

## Requisitos

- Python **3.11+**
- Docker y Docker Compose (para el stack con Nginx + 2 réplicas)
- [Terraform](https://www.terraform.io/downloads) **≥ 1.5** y [AWS CLI](https://aws.amazon.com/cli/) (solo para IaC / despliegue)

## Configuración

```bash
git clone <repo-url>
cd NTT-DATA
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Variables útiles en desarrollo:

| Variable        | Descripción                          |
|----------------|--------------------------------------|
| `JWT_SECRET`   | Secreto HS256 para firmar/validar JWT |
| `DOCS_ENABLED` | `true`/`false` — expone `/docs`      |
| `LOG_LEVEL`    | `INFO`, `DEBUG`, …                   |

## Comandos

```bash
ruff check src tests && ruff format src tests
pytest
mypy src/devops_app
python scripts/export_openapi.py   # actualiza openapi.yaml
```

## Docker Compose (balanceador + 2 nodos)

```bash
export JWT_SECRET="secreto-largo-mínimo-recomendado"
docker compose up --build
```

- Nginx: `http://localhost:8080`
- Health directo a un contenedor (no expuesto por defecto): solo vía red interna Compose.

## Terraform (AWS)

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edita terraform.tfvars (imagen ECR, jwt_secret, etc.)
terraform init
terraform plan
```

Credenciales AWS vía variables de entorno o `AWS_PROFILE`, **no** en archivos `.tf` versionados.

## Convenciones

- Mantener cobertura ≥ umbral definido en `pyproject.toml`.
- Tras cambios de contrato HTTP, regenerar `openapi.yaml` y actualizar tests.
