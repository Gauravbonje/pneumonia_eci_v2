# 18 — Infrastructure, Deployment & Operations

## 1. Verified Local Environment
- **Hardware:** Apple MacBook Air M2 (8-core CPU, 10-core GPU, 16 GB Unified Memory, 228 GiB SSD; `11.20 GiB` free after all builds/tests).
- **Runtimes:** Conda env `eci_v2` (Python `3.10.20`, PyTorch `2.14.1` MPS), Node.js `v25.6.1`, npm `11.9.0`, Homebrew PostgreSQL `16` (`:5432`), Homebrew Redis (`:6379`), Docker `29.2.1`.

## 2. Two Deployment Profiles (`infrastructure/`)
- **Profile A — Native macOS M2 Showcase (Verified & Operational):** Runs Homebrew PostgreSQL 16 + Homebrew Redis + native Uvicorn FastAPI (`:8000`) + native Celery `--pool=solo` MPS worker + Next.js production server (`:3000`). Required for Apple Silicon MPS access.
- **Profile B — Containerized Docker Compose (`infrastructure/compose.yaml`, `infrastructure/docker/Dockerfile.{api,worker,web}`):** Multi-service isolated Compose stack (`postgres:16-alpine`, `redis:7-alpine`, `api`, `worker`, `web`). Note: Linux Docker containers on macOS cannot access Apple MPS, so `Dockerfile.worker` targets **CPU execution**. `docker compose config` passed validation; full multi-GB Docker image builds were **intentionally deferred** to keep host SSD comfortably above the `8 GiB` safety floor.
- **CI Workflow (`.github/workflows/ci.yml`):** Defines `backend-checks` (`ruff`, `pytest tests/platform/unit`) and `frontend-checks` (`npm ci`, `typecheck`, `test`, `lint`, `build`) for GitHub Actions — **not yet executed on remote GitHub runner** (local checks run directly instead).

## 3. Operational Scripts (`scripts/`)
- `scripts/check_environment.sh`: Verifies `node`, `npm`, `eci_v2` Python, `>= 8 GiB` free disk, Postgres & Redis connectivity.
- `scripts/bootstrap_env_and_db.py`: Idempotently creates `.env` (`0600`) with random secrets if absent, provisions `eci_app` Postgres role + `eci_trustops` & `eci_trustops_test` DBs.
- `scripts/setup_local.sh`: Runs env check -> starts Redis (`--dir /opt/homebrew/var/db/redis`) -> runs DB bootstrap -> `alembic upgrade head` -> `seed_demo.py`.
- `scripts/start_local.sh`: Checks ports `8000`/`3000`, launches `api`, `worker`, `web` in `.runtime/*.pid` + `.runtime/*.log`, runs `status_local.sh`.
- `scripts/stop_local.sh`: Cleanly stops only PIDs tracked in `.runtime/*.pid` (never runs `killall`/`pkill`).
- `scripts/run_tests.sh`: Runs `unittest` (`15`), `pytest tests/platform` (`11`), `tsc --noEmit`, `vitest`, `eslint`.
- `scripts/reset_demo_scans.py`: Truncates transactional scan/job/audit tables, clears `storage/`, flushes Redis `0,1,2` while keeping seeded orgs/users/models/policies.
