# 16 — Complete Testing & Verification Evidence

All verification counts below reflect actual observed executions after final source edits (`3049042`).

## 1. Automated Suite Summary

| Suite | Command Executed | Scope & Real vs Mocked Infra | Result |
|---|---|---|---|
| **Research Regression** | `/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python -m unittest discover -s tests -v` | Real PyTorch MPS `EfficientNet-B4`, `AttentionGatedShortcutLoss` backward, `top_k_binary_mask`, sentinels, ECI bounds, regex parser (`tests/test_smoke.py`, `tests/test_pipeline_integration.py`) | **15 Passed, 0 Failed** (`1.176s`) |
| **PostgreSQL Schema & Alembic** | `pytest tests/platform/integration/test_db_schema.py -v` | Real PostgreSQL `eci_trustops_test`, Alembic `upgrade -> downgrade base -> upgrade head`, CHECK/FK/UNIQUE constraints & rollbacks | **2 Passed, 0 Failed** |
| **Policy, LLM & Security Units** | `pytest tests/platform/unit/test_policy_and_llm.py -v` | Pure policy math, cache keys, Argon2id, phone normalize, **mocked OpenAI clients** for LLM schema/hallucination/circuit-breaker | **6 Passed, 0 Failed** |
| **API Auth, RBAC, Tenant & Upload** | `pytest tests/platform/security/test_auth_rbac_upload.py -v` | FastAPI `TestClient` + real Postgres; mocked `dispatch_pending_outbox` for upload test to isolate API security | **2 Passed, 0 Failed** |
| **Worker MPS, Cache & Lease Recovery** | `pytest tests/platform/integration/test_worker_and_sse.py -v` | Real public X-ray `person100_bacteria_482.jpeg` on MPS, 5 real PNG artifacts, SSE replay, cross-org cache miss, `409` concurrent review, simulated stale lease reaper | **1 Passed, 0 Failed** (`11/11` `tests/platform` in `29.72s`) |
| **Backend Static Lint** | `ruff check platform_shared apps tests/platform scripts` | Ruff lint across all Python platform files | **0 Issues** |
| **Frontend Checks & Build** | `npm run typecheck && npm run test && npm run lint && npm run build` | `tsc --noEmit`, `vitest run` (`api.test.ts`), `eslint --max-warnings 0`, `next build` (`15/15` routes) | **2 Vitest Passed, 0 Warnings, Build Clean** |
| **Real Browser Playwright E2E** | `node tests/platform/e2e/trustops.e2e.mjs` | Live Chromium (`chrome-headless-shell-1228`) against live `:3000`, `:8000`, Celery MPS worker, Postgres, Redis (`invalid login -> operator upload -> SSE -> XAI -> reviewer submit -> admin audit`) | **Passed** (`scanId=c043899e-33a3-4987-b286-0136847c4446`) |
| **Offline `npm audit`** | `npm audit --omit=dev` | Audited inside offline sandbox | **Not Completed Offline** (`ENOTFOUND registry.npmjs.org`) |

## 2. Notable Test Fixes Encountered During Verification
1. **Celery `5.7` / `redis-py` VersionMismatch:** Initial `redis==5.3.1` failed in `.runtime/worker.log`; resolved by upgrading to `redis>=6.1,<7.0`.
2. **Playwright Cookie Same-Site Host Mismatch Prevented:** Aligned `trustops.e2e.mjs` `WEB_URL` to `http://localhost:3000` matching `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` so `SameSite=Lax` cookies persist cleanly across ports.
3. **ESLint Flat Config `.next` False Positives:** Added `ignores: [".next/**", "node_modules/**", "next-env.d.ts"]` to `apps/web/eslint.config.mjs`.
