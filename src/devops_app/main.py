import logging
import os
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Request, Response
from fastapi.responses import PlainTextResponse

from devops_app.config import get_settings
from devops_app.logging_config import setup_logging
from devops_app.schemas import DevOpsRequest, DevOpsResponse
from devops_app.security import require_devops_auth

logger = logging.getLogger("devops_app.main")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("app_started", extra={"message": "application_startup"})
    yield


def _docs_enabled() -> bool:
    return os.getenv("DOCS_ENABLED", "true").lower() in ("1", "true", "yes")


def create_app() -> FastAPI:
    app = FastAPI(
        title="DevOps Microservice",
        description=(
            "POST /DevOps — ejercicio DevOps. API implícita **v1** en `/DevOps`. "
            "Futuro: `/v2/DevOps` o header `Accept-Version`."
        ),
        version="0.1.0",
        lifespan=lifespan,
        openapi_url="/openapi.json" if _docs_enabled() else None,
        docs_url="/docs" if _docs_enabled() else None,
        redoc_url="/redoc" if _docs_enabled() else None,
    )

    @app.middleware("http")
    async def request_logging_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        rid = str(uuid.uuid4())
        start = time.perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
        finally:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            logger.info(
                "http_request",
                extra={
                    "message": "http_request",
                    "request_id": rid,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": elapsed_ms,
                },
            )
        response.headers["X-Request-Id"] = rid
        return response

    @app.get("/health", include_in_schema=True)
    async def health() -> dict[str, str]:
        """Liveness/readiness para balanceador (ALB). Sin API Key."""
        return {"status": "ok"}

    @app.post(
        "/DevOps",
        response_model=DevOpsResponse,
        summary="Procesar mensaje DevOps",
    )
    async def devops_post(
        body: DevOpsRequest,
        jwt_payload: Annotated[dict[str, Any], Depends(require_devops_auth)],
    ) -> DevOpsResponse:
        jti = jwt_payload.get("jti")
        logger.info(
            "devops_success",
            extra={
                "message": "devops_post_ok",
                "jti": jti,
                "to": body.to,
            },
        )
        msg = f"Hello {body.to} your message will be sent"
        return DevOpsResponse(message=msg)

    @app.api_route(
        "/DevOps",
        methods=["GET", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"],
        include_in_schema=False,
    )
    async def devops_wrong_method() -> PlainTextResponse:
        return PlainTextResponse(content="ERROR", status_code=405)

    return app


app = create_app()
