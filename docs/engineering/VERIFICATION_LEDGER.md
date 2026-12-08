# ECI TrustOps — Verification Ledger

| ID | Component | Exact Command | Expected | Actual | Status |
|---|---|---|---|---|---|
| V-001 | Research Suite | `python -m unittest discover -s tests -v` | All research tests pass | `15 tests in 1.635s OK` | VERIFIED |
| V-002 | MPS Research Engine | `scratch/phase0_smoke.py` | Safe `weights_only=True` load + 4 XAI + ECI | `13.59s` on `mps`, `prob=0.8444`, `eci=0.0333`, 4/4 `VALID` | VERIFIED |
| V-003 | Alembic & Postgres Schema | `pytest tests/platform/integration/test_db_schema.py -v` | Migration cycle + constraints pass | `2 passed` (`downgrade base -> upgrade head`, CHECK/FK/UNIQUE) | VERIFIED |
| V-004 | Policy, LLM & Security Units | `pytest tests/platform/unit/test_policy_and_llm.py -v` | Deterministic policy, mocked LLM guardrails, Argon2id pass | `6 passed` (LLM external calls mocked cleanly) | VERIFIED |
| V-005 | Auth, RBAC, Tenant & Upload Security | `pytest tests/platform/security/test_auth_rbac_upload.py -v` | 401/403/404/409/415 security boundaries pass | `2 passed` | VERIFIED |
| V-006 | Worker Pipeline, Cache & Crash Recovery | `pytest tests/platform/integration/test_worker_and_sse.py -v` | Real X-ray MPS worker + cache isolation + stale lease recovery pass | `1 passed` (`11/11` total `tests/platform` passed) | VERIFIED |
| V-007 | Frontend Typecheck, Vitest, ESLint, Build | `npm run typecheck && npm run test && npm run lint && npm run build` | Zero TS/ESLint errors, build compiles | Passed (`2/2` Vitest, `0` warnings, `15/15` routes built) | VERIFIED |
| V-008 | Backend Linting | `ruff check platform_shared apps tests/platform scripts` | Zero lint errors | Passed (`0` remaining) | VERIFIED |
| V-009 | Playwright Real Browser E2E | `node tests/platform/e2e/trustops.e2e.mjs` | Login -> Upload -> SSE -> XAI -> Review -> Admin Audit passes | `PLAYWRIGHT E2E FULL WORKFLOW PASSED` | VERIFIED |
| V-010 | Locust Load Benchmark | `locust -f tests/platform/load/locustfile.py --headless` (`10u` & `25u`) | Stable async admission + backpressure | `10u`: `380 reqs, 0% err, p50=9ms, p95=30ms`; `25u`: `902 reqs, 0% err, p50=9ms, p95=21ms` | VERIFIED |
| V-011 | Docker Compose Config | `POSTGRES_PASSWORD=verify_only docker compose -f infrastructure/compose.yaml config` | Valid Compose schema | `Compose config VALID` (full image build deferred for SSD space) | PARTIALLY VERIFIED |
| V-012 | Live External LLM Provider | Requires user `LLM_API_KEY` | Live provider response verified | Disabled by default (`LLM_ENABLED=false`); mocked tests verified | PENDING USER KEY |
