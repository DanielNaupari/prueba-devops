import time
import uuid

import jwt
import pytest
from httpx import AsyncClient

API_KEY = "2f5ae96c-b558-4c7b-a590-a501ae1c3f6c"


def _jwt(secret: str | None = None) -> str:
    import os

    s = secret or os.environ["JWT_SECRET"]
    return jwt.encode(
        {"jti": str(uuid.uuid4()), "exp": int(time.time()) + 300},
        s,
        algorithm="HS256",
    )


@pytest.mark.asyncio
async def test_health_ok(client: AsyncClient) -> None:
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_devops_post_success(client: AsyncClient, api_headers: dict[str, str]) -> None:
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=api_headers)
    assert r.status_code == 200
    assert r.json() == {"message": "Hello Juan Perez your message will be sent"}


@pytest.mark.asyncio
async def test_devops_post_jwt_key_header_alias(client: AsyncClient) -> None:
    headers = {
        "X-Parse-REST-API-Key": API_KEY,
        "X-JWT-KEY": _jwt(),
        "Content-Type": "application/json",
    }
    body = {
        "message": "This is a test",
        "to": "Ana",
        "from": "Bob",
        "timeToLifeSec": 1,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 200
    assert r.json()["message"] == "Hello Ana your message will be sent"


@pytest.mark.asyncio
async def test_devops_get_returns_error(client: AsyncClient) -> None:
    r = await client.get("/DevOps")
    assert r.status_code == 405
    assert r.text == "ERROR"


@pytest.mark.asyncio
async def test_devops_put_returns_error(client: AsyncClient) -> None:
    r = await client.put("/DevOps")
    assert r.status_code == 405
    assert r.text == "ERROR"


@pytest.mark.asyncio
async def test_devops_missing_api_key(client: AsyncClient) -> None:
    headers = {"X-JWT-KWY": _jwt(), "Content-Type": "application/json"}
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_devops_wrong_api_key(client: AsyncClient) -> None:
    headers = {
        "X-Parse-REST-API-Key": "wrong-key",
        "X-JWT-KWY": _jwt(),
        "Content-Type": "application/json",
    }
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_devops_missing_jwt(client: AsyncClient) -> None:
    headers = {"X-Parse-REST-API-Key": API_KEY, "Content-Type": "application/json"}
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_devops_invalid_jwt(client: AsyncClient) -> None:
    headers = {
        "X-Parse-REST-API-Key": API_KEY,
        "X-JWT-KWY": "not-a-jwt",
        "Content-Type": "application/json",
    }
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_devops_jwt_without_jti(client: AsyncClient) -> None:
    import os

    token = jwt.encode({"exp": int(time.time()) + 300}, os.environ["JWT_SECRET"], algorithm="HS256")
    headers = {
        "X-Parse-REST-API-Key": API_KEY,
        "X-JWT-KWY": token,
        "Content-Type": "application/json",
    }
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 45,
    }
    r = await client.post("/DevOps", json=body, headers=headers)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_devops_validation_time_to_life(
    client: AsyncClient,
    api_headers: dict[str, str],
) -> None:
    body = {
        "message": "This is a test",
        "to": "Juan Perez",
        "from": "Rita Asturia",
        "timeToLifeSec": 0,
    }
    r = await client.post("/DevOps", json=body, headers=api_headers)
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_openapi_contains_devops(client: AsyncClient) -> None:
    r = await client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    paths = spec.get("paths", {})
    assert "/DevOps" in paths
    assert "post" in paths["/DevOps"]
