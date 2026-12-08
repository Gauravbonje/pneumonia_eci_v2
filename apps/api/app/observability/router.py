"""Liveness and dependency readiness probes without exposing internal secrets."""

from __future__ import annotations

import redis
from fastapi import APIRouter, Response
from sqlalchemy import text

from platform_shared.config import get_settings
from platform_shared.database import get_engine

router = APIRouter(tags=["health"])


@router.get("/health/live")
def health_live():
    return {"status": "alive"}


@router.get("/health/ready")
def health_ready(response: Response):
    db_ok = False
    redis_ok = False

    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    try:
        rclient = redis.from_url(get_settings().redis_url, socket_connect_timeout=0.5, socket_timeout=0.5)
        redis_ok = bool(rclient.ping())
    except Exception:
        redis_ok = False

    ready = db_ok and redis_ok
    if not ready:
        response.status_code = 503
    return {
        "status": "ready" if ready else "degraded",
        "dependencies": {
            "postgres": "up" if db_ok else "down",
            "redis": "up" if redis_ok else "down",
        },
    }
