"""Idempotently create local .env (without overwriting existing) and provision dedicated Postgres DBs."""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from urllib.parse import quote_plus

import psycopg

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT_DIR / ".env"


def ensure_env_file() -> dict[str, str]:
    if ENV_PATH.exists():
        values: dict[str, str] = {}
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                values[k.strip()] = v.strip()
        return values

    app_secret = secrets.token_hex(32)
    db_pass = secrets.token_urlsafe(18).replace("@", "A").replace("/", "B").replace(":", "C")
    db_pass_enc = quote_plus(db_pass)

    content = f"""APP_ENV=development
APP_SECRET_KEY={app_secret}
COOKIE_SECURE=false
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

DATABASE_URL=postgresql+psycopg://eci_app:{db_pass_enc}@localhost:5432/eci_trustops
TEST_DATABASE_URL=postgresql+psycopg://eci_app:{db_pass_enc}@localhost:5432/eci_trustops_test

REDIS_URL=redis://127.0.0.1:6379/0
CELERY_BROKER_URL=redis://127.0.0.1:6379/1
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/2

STORAGE_ROOT=./storage
MAX_UPLOAD_MB=15
MAX_IMAGE_PIXELS=25000000
MAX_ACTIVE_JOBS_PER_ORG=25

SESSION_TTL_HOURS=12
DEV_OTP_ENABLED=false

LLM_ENABLED=false
LLM_PROVIDER=
LLM_BASE_URL=
LLM_MODEL=
LLM_API_KEY=
LLM_TIMEOUT_SECONDS=10
LLM_MAX_TOKENS=350

NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
"""
    ENV_PATH.write_text(content, encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)
    return {
        "DB_USER": "eci_app",
        "DB_PASS": db_pass,
        "DATABASE_URL": f"postgresql+psycopg://eci_app:{db_pass_enc}@localhost:5432/eci_trustops",
    }


def provision_postgres() -> None:
    env_map: dict[str, str] = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#") and "=" in s:
            k, v = s.split("=", 1)
            env_map[k.strip()] = v.strip()

    db_url = env_map["DATABASE_URL"]
    # Extract password between eci_app: and @localhost
    cred_part = db_url.split("://", 1)[1].split("@", 1)[0]
    role_name, role_pass = cred_part.split(":", 1)

    with psycopg.connect("dbname=postgres host=localhost port=5432", autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role_name,))
            if cur.fetchone() is None:
                cur.execute(
                    f"CREATE ROLE {role_name} WITH LOGIN PASSWORD '{role_pass}' NOSUPERUSER NOCREATEDB NOCREATEROLE;"
                )
            else:
                cur.execute(f"ALTER ROLE {role_name} WITH LOGIN PASSWORD '{role_pass}';")

            for db_name in ("eci_trustops", "eci_trustops_test"):
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                if cur.fetchone() is None:
                    cur.execute(f"CREATE DATABASE {db_name} OWNER {role_name};")

    for db_name in ("eci_trustops", "eci_trustops_test"):
        with psycopg.connect(f"dbname={db_name} host=localhost port=5432", autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(f"GRANT ALL PRIVILEGES ON SCHEMA public TO {role_name};")
    print("PostgreSQL role and dedicated databases (eci_trustops, eci_trustops_test) ready.")


if __name__ == "__main__":
    ensure_env_file()
    provision_postgres()
