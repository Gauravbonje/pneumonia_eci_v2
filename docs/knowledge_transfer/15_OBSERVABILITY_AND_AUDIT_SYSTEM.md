# 15 — Observability, Structured Logging & Audit System

## 1. Structured Logging & Correlation Traceability (`apps/api/app/core/logging_config.py`)
- Uses `JsonFormatter` outputting UTC `timestamp`, `severity`, `component`, `message`, `request_id`, `correlation_id`.
- `request_context_and_security_headers` middleware (`apps/api/app/main.py:67-81`) creates `request_id`, preserves inbound `X-Correlation-ID` (or defaults to `request_id`), propagates it into `OutboxEvent.payload["correlation_id"]` -> Celery task -> `AuditEvent.correlation_id`.
- **Log Redaction:** `redact_sensitive_fields()` recursively replaces keys matching `(password|secret|token|cookie|authorization|api_key|otp|code_hash)` with `"[REDACTED]"`.

## 2. Health Probes & Admin Metrics (`/health/*`, `/api/v1/admin/metrics`)
- `GET /health/live`: Process availability (`200`).
- `GET /health/ready`: Checks PostgreSQL `SELECT 1` and Redis `PING` (`200 ready` or `503 degraded` without leaking connection strings).
- `GET /api/v1/admin/metrics` (Admin-only, org-scoped):
  - **Calculated directly from PostgreSQL:** `total_scans`, `pending_reviews`, `job_counts` by status, `queue_depth`, `outbox_pending`, `cache_hits`, `cache_hit_rate`, `runtime_ms_p50` & `runtime_ms_p95` (over last 200 completed `AnalysisResult` rows), `llm_stats` by status.
  - **Measured from Redis:** `redis_connected` and `worker_alive` (`eci_worker:heartbeat` fresh `< 35s`).
  - **Not Implemented:** No Prometheus/OpenTelemetry collector or Grafana server; API HTTP request latency percentile buckets are measured via Locust benchmarks rather than persisted inside Redis.

## 3. Audit Trail (`apps/api/app/audit/service.py`, `audit_events` table)
- **Events Recorded:** `AUTH_LOGIN_SUCCESS`, `AUTH_LOGIN_FAILED`, `AUTH_LOGOUT`, `SCAN_CREATED`, `SCAN_UPLOAD_REJECTED`, `JOB_RETRIED`, `JOB_CANCELLED`, `REVIEW_SUBMITTED`, `MODEL_ACTIVATED`, `MODEL_ACTIVATION_REJECTED`, `USER_ROLE_UPDATED`.
- **Integrity Note:** Enforces application-level append-only inserts with read-only admin endpoint exposure (`GET /api/v1/admin/audit`). Cryptographic Merkle/hash-chaining immutability is **not** implemented.

## 4. Operational Debugging Guide
- **Runtime Logs:** Stored in `.runtime/api.log`, `.runtime/worker.log`, `.runtime/web.log` when launched via `scripts/start_local.sh`.
- **Check Health & Processes:** `bash scripts/status_local.sh` (`api`, `worker`, `web` PIDs + `curl -sf http://localhost:8000/health/ready`).
- **Common Triage Commands:**
  - Redis check: `/opt/homebrew/bin/redis-cli -h 127.0.0.1 -p 6379 ping`
  - Postgres check: `/opt/homebrew/opt/libpq/bin/pg_isready -h localhost -p 5432`
  - Inspect stuck jobs: query `processing_jobs` where `status = 'PROCESSING'` and `lease_expires_at < NOW()`.
