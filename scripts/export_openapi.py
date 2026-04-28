#!/usr/bin/env python3
"""Exporta openapi.yaml desde la app FastAPI (misma fuente que /openapi.json)."""

import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

os.environ.setdefault("JWT_SECRET", "export-openapi-dummy-secret-32chars!")
os.environ.setdefault("DOCS_ENABLED", "true")

from devops_app.main import create_app  # noqa: E402


def main() -> None:
    spec = create_app().openapi()
    out = ROOT / "openapi.yaml"
    out.write_text(yaml.safe_dump(spec, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
