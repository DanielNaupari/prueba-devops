import hmac
import logging
from typing import Annotated, Any

import jwt
from fastapi import Depends, Header, HTTPException, Request, status
from jwt import InvalidTokenError

from devops_app.config import Settings, get_settings

logger = logging.getLogger("devops_app.security")

JWT_HEADERS = ("x-jwt-kwy", "x-jwt-key")


def _compare_api_key(received: str | None, expected: str) -> bool:
    """Comparación en tiempo constante cuando las longitudes coinciden."""
    if received is None:
        received = ""
    a = received.encode("utf-8")
    b = expected.encode("utf-8")
    if len(a) != len(b):
        # Misma coste aproximado sin filtrar longitud vía compare_digest de basura
        hmac.compare_digest(b, b)
        return False
    return hmac.compare_digest(a, b)


def _get_jwt_from_headers(request: Request) -> str | None:
    for name in JWT_HEADERS:
        v = request.headers.get(name)
        if v:
            return v.strip()
    return None


def verify_jwt(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, Any]:
    token = _get_jwt_from_headers(request)
    if not token:
        logger.warning("jwt_missing", extra={"event": "auth_failure", "reason": "missing_jwt"})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "jti"]},
        )
    except InvalidTokenError:
        logger.warning("jwt_invalid", extra={"event": "auth_failure", "reason": "invalid_jwt"})
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
        ) from None
    return payload


async def require_devops_auth(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    x_parse_rest_api_key: Annotated[str | None, Header(alias="X-Parse-REST-API-Key")] = None,
) -> dict[str, Any]:
    """API Key + JWT en un solo paso (orden garantizado)."""
    if not _compare_api_key(x_parse_rest_api_key, settings.api_key_expected):
        logger.warning(
            "api_key_rejected",
            extra={"event": "auth_failure", "reason": "invalid_api_key"},
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return verify_jwt(request, settings)
