"""Consistent domain exceptions and HTTP error envelope."""

from __future__ import annotations

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from apps.api.app.core.logging_config import request_id_var


class DomainError(HTTPException):
    def __init__(self, status_code: int, error_code: str, detail: str, headers: dict[str, str] | None = None):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code


async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": exc.error_code,
            "request_id": request_id_var.get(),
        },
        headers=exc.headers,
    )


async def generic_http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "request_id": request_id_var.get(),
        },
        headers=exc.headers,
    )
