# ECI TrustOps — Execution Plan & Resume Instructions

## Execution Sequence
1. Phase 0–1: Audit + Architecture/Contracts/Threat Model (**DONE**)
2. Phase 2–8: Core P0+P1 Backend Foundation (`platform_shared/`, `apps/api/`, `apps/worker/`, `migrations/`)
   - Install lightweight backend deps into `eci_v2`: `fastapi`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `celery`, `redis`, `argon2-cffi`, `phonenumbers`, `pytest`, `httpx`, `ruff`, `locust`, `openai`.
   - Create isolated DB `eci_trustops` + `eci_trustops_test` and dedicated DB role in Homebrew PostgreSQL 16.
   - Start local Homebrew Redis server cleanly.
   - Build vertical slice first: Auth -> Scan Upload -> Outbox/Redis/Worker -> Research Engine -> Policy Engine -> Review Workflow -> SSE.
3. Phase 9–10: Next.js 15 TypeScript + Tailwind frontend (`apps/web/`) with Playwright E2E verification.
4. Phase 11–14: Model Registry, Cache isolation, Optional LLM adapter + Circuit Breaker, Observability metrics, Security Hardening.
5. Phase 15–20: Full Pytest + Security + Playwright + Load tests + Dockerfiles/Compose + Startup/Shutdown scripts + Demo Seed + Final Verification.

## How to Resume If Interrupted (`RESUME_INSTRUCTIONS.md`)
1. Read `docs/engineering/MASTER_PROGRESS.md` and latest `docs/engineering/phase_reports/PHASE_*.md`.
2. Activate conda environment: `conda activate eci_v2`.
3. Verify Postgres (`pg_isready`) and Redis (`redis-cli ping`).
4. Check `git status` on `feature/eci-trustops-platform`.
5. Run existing tests: `pytest tests/` and `python -m unittest discover -s tests`.
