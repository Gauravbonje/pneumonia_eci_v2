"""Central runtime configuration loaded from environment without secret leakage."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _load_dotenv_if_present(root_dir: Path) -> None:
    env_path = root_dir / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        os.environ.setdefault(key, val)


ROOT_DIR = Path(__file__).resolve().parent.parent
_load_dotenv_if_present(ROOT_DIR)


def _as_bool(val: str | None, default: bool = False) -> bool:
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_secret_key: str
    cookie_secure: bool
    cors_allowed_origins: tuple[str, ...]

    database_url: str
    test_database_url: str

    redis_url: str
    celery_broker_url: str
    celery_result_backend: str

    storage_root: Path
    max_upload_bytes: int
    max_image_pixels: int
    max_active_jobs_per_org: int

    session_ttl_hours: int
    dev_otp_enabled: bool

    llm_enabled: bool
    llm_provider: str
    llm_base_url: str
    llm_model: str
    llm_api_key: str
    llm_timeout_seconds: int
    llm_max_tokens: int

    min_free_disk_gb: float = 8.0


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    storage_raw = os.getenv("STORAGE_ROOT", "./storage")
    storage_path = Path(storage_raw)
    if not storage_path.is_absolute():
        storage_path = (ROOT_DIR / storage_path).resolve()

    cors_raw = os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    origins = tuple(o.strip() for o in cors_raw.split(",") if o.strip())

    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        app_secret_key=os.getenv("APP_SECRET_KEY", "dev-insecure-change-me"),
        cookie_secure=_as_bool(os.getenv("COOKIE_SECURE"), False),
        cors_allowed_origins=origins,
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://eci_app:eci_app_dev@localhost:5432/eci_trustops",
        ),
        test_database_url=os.getenv(
            "TEST_DATABASE_URL",
            "postgresql+psycopg://eci_app:eci_app_dev@localhost:5432/eci_trustops_test",
        ),
        redis_url=os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0"),
        celery_broker_url=os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/1"),
        celery_result_backend=os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/2"),
        storage_root=storage_path,
        max_upload_bytes=int(os.getenv("MAX_UPLOAD_MB", "15")) * 1024 * 1024,
        max_image_pixels=int(os.getenv("MAX_IMAGE_PIXELS", "25000000")),
        max_active_jobs_per_org=int(os.getenv("MAX_ACTIVE_JOBS_PER_ORG", "25")),
        session_ttl_hours=int(os.getenv("SESSION_TTL_HOURS", "12")),
        dev_otp_enabled=_as_bool(os.getenv("DEV_OTP_ENABLED"), False),
        llm_enabled=_as_bool(os.getenv("LLM_ENABLED"), False),
        llm_provider=os.getenv("LLM_PROVIDER", ""),
        llm_base_url=os.getenv("LLM_BASE_URL", ""),
        llm_model=os.getenv("LLM_MODEL", ""),
        llm_api_key=os.getenv("LLM_API_KEY", ""),
        llm_timeout_seconds=int(os.getenv("LLM_TIMEOUT_SECONDS", "10")),
        llm_max_tokens=int(os.getenv("LLM_MAX_TOKENS", "350")),
    )
