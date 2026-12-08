# ECI TrustOps — Storage Ledger

| Phase | Action | Free Space Measured | Delta vs Baseline (`12 GiB`) |
|---|---|---|---|
| Phase 0 | Repository audit & baseline smoke test | `12 GiB` | `0` |
| Phase 2 | Added FastAPI/SQLAlchemy/Alembic/Celery/Redis/Argon2/Pytest/Locust into `eci_v2` | `12 GiB` (`11.9+ GiB`) | `~0.1 GiB` |
| Phase 9 | Installed Next.js 15 / React 19 / Tailwind / Playwright deps & compiled `.next` | `11.48 GiB` | `~0.52 GiB` |
| Phase 15–19 | Ran Playwright E2E, Locust artifacts, and `reset_demo_scans` cleanup | `11.37+ GiB` | `~0.63 GiB` total (well under `2.0 GiB` budget and above `8.0 GiB` safety floor) |
