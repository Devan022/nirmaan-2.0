from __future__ import annotations

import logging
import re
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.auth_router import router as auth_router
from app.config import get_settings
from app.db import database_is_ready, dispose_engine
from app.logging import configure_logging

logger = logging.getLogger(__name__)
request_id_pattern = re.compile(r"^[A-Za-z0-9_-]{8,128}$")


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        supplied_request_id = request.headers.get("X-Request-ID", "")
        request_id = (
            supplied_request_id
            if request_id_pattern.fullmatch(supplied_request_id)
            else str(uuid.uuid4())
        )
        started_at = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            logger.exception(
                "unhandled request error",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                },
            )
            response = JSONResponse(status_code=500, content={"detail": "Internal server error"})

        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - started_at) * 1000, 2),
            },
        )
        return response


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    settings.validate_runtime()
    configure_logging(settings.log_level)
    logger.info("application started", extra={"environment": settings.app_env})
    try:
        yield
    finally:
        dispose_engine()
        logger.info("application stopped")


settings = get_settings()
app = FastAPI(
    title="NIRMAAN 2.0 API",
    version="0.1.0",
    openapi_url="/openapi.json",
    debug=False,
    lifespan=lifespan,
)

if settings.cors_origin_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "Idempotency-Key",
            "X-CSRF-Token",
            "X-Request-ID",
        ],
    )

if settings.trusted_proxy_ip_list:
    app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=settings.trusted_proxy_ip_list)

app.add_middleware(RequestContextMiddleware)
app.include_router(auth_router)


@app.get("/health", tags=["infrastructure"])
def health() -> dict[str, str]:
    """Infrastructure liveness check; not a product endpoint."""
    return {"status": "ok"}


@app.get("/api/health", tags=["infrastructure"], include_in_schema=False)
def public_health() -> dict[str, str]:
    """Liveness alias for the Vercel Services public `/api/*` route."""
    return health()


@app.get("/readyz", tags=["infrastructure"], include_in_schema=False)
def readiness() -> Response:
    """Readiness check that only reports a generic availability result."""
    if database_is_ready():
        return JSONResponse({"status": "ready"})
    return JSONResponse(status_code=503, content={"status": "unavailable"})


@app.get("/api/readyz", tags=["infrastructure"], include_in_schema=False)
def public_readiness() -> Response:
    """Readiness alias for the Vercel Services public `/api/*` route."""
    return readiness()
