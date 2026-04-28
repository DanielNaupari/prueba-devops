import os
import time
import uuid

import jwt
import pytest
from httpx import ASGITransport, AsyncClient

os.environ.setdefault("JWT_SECRET", "test-secret-key-for-ci-only-32chars!!")
os.environ.setdefault("DOCS_ENABLED", "true")

from devops_app.main import create_app  # noqa: E402


def _make_jwt() -> str:
    return jwt.encode(
        {"jti": str(uuid.uuid4()), "exp": int(time.time()) + 300},
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def client() -> AsyncClient:
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def api_headers() -> dict[str, str]:
    return {
        "X-Parse-REST-API-Key": "2f5ae96c-b558-4c7b-a590-a501ae1c3f6c",
        "X-JWT-KWY": _make_jwt(),
        "Content-Type": "application/json",
    }
