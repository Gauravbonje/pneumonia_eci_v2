# 07 — Complete REST & SSE API Contracts

Sanitized OpenAPI 3.1 schema exported directly from FastAPI (`25` paths) at `docs/knowledge_transfer/openapi_sanitized.json`. Every protected route enforces `HttpOnly` cookie session + tenant scoping, and all mutations require `X-CSRF-Token`.

## 1. Endpoint Inventory

| Method | Path | Auth / Allowed Roles | Key Behavior & Side Effects | Source Ref |
|---|---|---|---|---|
| `GET` | `/health/live` | Public | Returns `{"status": "alive"}` (`200`). | `apps/api/app/observability/router.py:15` |
| `GET` | `/health/ready` | Public | Runs Postgres `SELECT 1` + Redis `PING` (`200` or `503`). | `apps/api/app/observability/router.py:20` |
| `POST` | `/api/v1/auth/login` | Public | Rate-limited (`5/min/IP+phone`), Argon2id verify, sets `eci_session` cookie + returns CSRF token & user/org/role. | `apps/api/app/auth/router.py:201` |
| `POST` | `/api/v1/auth/logout` | Any auth + CSRF | Revokes `auth_sessions.revoked_at`, clears cookie, logs `AUTH_LOGOUT`. | `apps/api/app/auth/router.py:252` |
| `GET` | `/api/v1/auth/me` | Any auth | Resolves current session user, organization, role, `csrf_token`. | `apps/api/app/auth/router.py:274` |
| `POST` | `/api/v1/auth/otp/request` | Public (`DEV_OTP_ENABLED=false` -> `501`) | Creates development-only challenge in `otp_challenges` when enabled in dev. | `apps/api/app/auth/router.py:293` |
| `POST` | `/api/v1/auth/otp/verify` | Public (`DEV_OTP_ENABLED=false` -> `501`) | Verifies OTP (5 max attempts), marks consumed, issues session. | `apps/api/app/auth/router.py:331` |
| `POST` | `/api/v1/scans` | `operator`, `reviewer`, `admin` + CSRF | Multipart upload (`202`), disk check, `Idempotency-Key` (`409` conflict), org job cap (`429`), magic-byte + bomb check (`413`/`415`/`400`), stores `Scan`+`ProcessingJob`+`OutboxEvent`. | `apps/api/app/scans/router.py:52` |
| `GET` | `/api/v1/scans` | Any auth | Paginated org-scoped scans (`limit`, `offset`, `review_status`). | `apps/api/app/scans/router.py:243` |
| `GET` | `/api/v1/scans/{scan_id}` | Any auth (org-scoped `404`) | Scan metadata, latest job summary, reviews list. | `apps/api/app/scans/router.py:306` |
| `GET` | `/api/v1/scans/{scan_id}/analysis` | Any auth (org-scoped `404`) | Prediction, probability, ECI breakdown, artifacts, deterministic policy, LLM/fallback summary. | `apps/api/app/scans/router.py:362` |
| `GET` | `/api/v1/artifacts/{artifact_ref}` | Any auth (org-scoped `404`) | Streams private PNG/JPEG bytes (`nosniff`, `private` cache). | `apps/api/app/scans/router.py:443` |
| `GET` | `/api/v1/jobs` | Any auth (`operator` filtered to own) | Paginated jobs list (`limit`, `offset`, `status`). | `apps/api/app/jobs/router.py:47` |
| `GET` | `/api/v1/jobs/{job_id}` | Any auth (org-scoped `404`) | Job state + ordered `job_events`. | `apps/api/app/jobs/router.py:67` |
| `POST` | `/api/v1/jobs/{job_id}/retry` | `operator`, `reviewer`, `admin` + CSRF | Retries `FAILED`/`CANCELLED` -> `QUEUED` via outbox (`409` invalid state). | `apps/api/app/jobs/router.py:92` |
| `POST` | `/api/v1/jobs/{job_id}/cancel` | `operator`, `admin` + CSRF | Cancels `QUEUED`/`RETRY_WAIT` -> `CANCELLED` (`409` invalid state). | `apps/api/app/jobs/router.py:143` |
| `GET` | `/api/v1/jobs/{job_id}/events` | Any auth (org-scoped `404`) | `text/event-stream` SSE with `Last-Event-ID` / `since_seq` replay + Redis PubSub + `STREAM_END`. | `apps/api/app/jobs/router.py:194` |
| `GET` | `/api/v1/reviews` | `reviewer`, `admin` | Prioritized review queue (`PENDING_REVIEW`, `REOPENED` first). | `apps/api/app/reviews/router.py:31` |
| `GET` | `/api/v1/reviews/{scan_id}` | `reviewer`, `admin` | Scan review status, `review_version`, ordered review history. | `apps/api/app/reviews/router.py:88` |
| `POST` | `/api/v1/scans/{scan_id}/reviews` | **`reviewer` ONLY** + CSRF | Submits decision + quality + notes with `expected_version` lock (`409` conflict); Admin gets `403`. | `apps/api/app/reviews/router.py:118` |
| `GET` | `/api/v1/models` | Any auth | Lists registered `ModelVersion` & `PolicyVersion` entries. | `apps/api/app/model_registry/router.py:31` |
| `POST` | `/api/v1/models/{model_id}/activate` | `admin` ONLY + CSRF | Verifies checkpoint file + SHA-256 checksum, activates model, pins existing jobs. | `apps/api/app/model_registry/router.py:72` |
| `GET` | `/api/v1/admin/users` | `admin` ONLY | Lists org users and active roles. | `apps/api/app/admin/router.py:39` |
| `PATCH` | `/api/v1/admin/users/{user_id}/role` | `admin` ONLY + CSRF | Updates role (`operator|reviewer|admin`), blocks self-modification (`400`). | `apps/api/app/admin/router.py:67` |
| `GET` | `/api/v1/admin/audit` | `admin` ONLY | Paginated org-scoped append-only audit log (`limit`, `offset`, `action`). | `apps/api/app/admin/router.py:102` |
| `GET` | `/api/v1/admin/metrics` | `admin` ONLY | Live PG+Redis metrics: counts, queue depth, outbox pending, cache hit rate, p50/p95 ms, worker heartbeat, LLM stats. | `apps/api/app/admin/router.py:136` |

## 2. Illustrative Request/Response Formats
**Upload (`POST /api/v1/scans`) -> `202 Accepted`:**
```json
{
  "scan_id": "31a73e31-a2a2-4e18-be68-653f17dd6130",
  "job_id": "8e110c90-...",
  "status": "QUEUED",
  "status_url": "/api/v1/jobs/8e110c90-...",
  "events_url": "/api/v1/jobs/8e110c90-.../events",
  "model_version": "efficientnet-b4-mitigated:v2.0-mitigated",
  "policy_version": "eci_research_default@v2.0"
}
```
**Standard Error Envelope (`DomainError`):**
```json
{
  "detail": "Insufficient permissions for this operation.",
  "error_code": "ROLE_FORBIDDEN",
  "request_id": "uuid-v4"
}
```
