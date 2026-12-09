"""FastAPI application entrypoint for ECI TrustOps Modular Monolith."""

from __future__ import annotations

import asyncio
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from apps.api.app.admin.router import router as admin_router
from apps.api.app.auth.router import router as auth_router
from apps.api.app.core.errors import DomainError, domain_error_handler, generic_http_error_handler
from apps.api.app.core.logging_config import correlation_id_var, get_logger, request_id_var
from apps.api.app.jobs.outbox import dispatch_pending_outbox
from apps.api.app.jobs.router import router as jobs_router
from apps.api.app.model_registry.router import router as models_router
from apps.api.app.observability.router import router as health_router
from apps.api.app.reviews.router import router as reviews_router
from apps.api.app.scans.router import router as scans_router
from platform_shared.config import get_settings
from platform_shared.database import get_session_factory

logger = get_logger("api")


async def _outbox_relay_loop(stop_event: asyncio.Event) -> None:
    factory = get_session_factory()
    while not stop_event.is_set():
        try:
            with factory() as db:
                dispatch_pending_outbox(db, batch_size=20)
        except Exception as exc:
            logger.warning("outbox_relay_cycle_failed", extra={"extra_fields": {"error": str(exc)[:200]}})
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=3.0)
        except asyncio.TimeoutError:
            continue


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = asyncio.Event()
    relay_task = asyncio.create_task(_outbox_relay_loop(stop_event))
    try:
        yield
    finally:
        stop_event.set()
        await relay_task


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ECI TrustOps API",
        version="1.0.0",
        description="Explainable AI Governance and Human-in-the-Loop Medical Imaging Platform.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_allowed_origins),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-CSRF-Token", "Idempotency-Key", "X-Correlation-ID"],
    )

    @app.middleware("http")
    async def request_context_and_security_headers(request: Request, call_next):
        req_id = str(uuid.uuid4())
        corr_id = request.headers.get("X-Correlation-ID") or req_id
        tok_r = request_id_var.set(req_id)
        tok_c = correlation_id_var.set(corr_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            response.headers["X-Correlation-ID"] = corr_id
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            return response
        finally:
            request_id_var.reset(tok_r)
            correlation_id_var.reset(tok_c)

    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(HTTPException, generic_http_error_handler)

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(scans_router)
    app.include_router(jobs_router)
    app.include_router(reviews_router)
    app.include_router(models_router)
    app.include_router(admin_router)

    return app


app = create_app()
