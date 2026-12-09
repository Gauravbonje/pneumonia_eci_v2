# 10 — Asynchronous Processing, Distributed Patterns & SSE

## 1. Celery & Redis Architecture
- **Broker & Backend:** Redis `db 1` (`CELERY_BROKER_URL`), Redis `db 2` (`CELERY_RESULT_BACKEND`), Redis `db 0` (`REDIS_URL` for rate-limits, Pub/Sub, worker heartbeat). `[SOURCE: platform_shared/config.py:75-78]`
- **Worker Configuration (`apps/worker/celery_app.py`):** Queue `eci_inference`, `task_acks_late=True`, `task_reject_on_worker_lost=True`, `worker_prefetch_multiplier=1`, `worker_concurrency=1`, launched with `--pool=solo` so macOS Apple Metal (MPS) unified memory context is never forked or contended.
- **Note:** Celery `soft_time_limit` / `SIGALRM` hard timeouts behave inconsistently on `solo`/macOS threads; bounded execution relies on stage lease renewal (`LEASE_SECONDS = 180`), `fast_mode` step bounds, and `recover_stale_jobs()` reaper.

## 2. Job State Machine (Separate from Review State Machine)
```mermaid
stateDiagram-v2
    [*] --> QUEUED : POST /scans (TX)
    QUEUED --> PROCESSING : worker_claim (attempt_count += 1)
    QUEUED --> CANCELLED : POST /jobs/{id}/cancel
    PROCESSING --> COMPLETED : artifacts + policy persisted (TX)
    PROCESSING --> RETRY_WAIT : transient error OR expired lease (attempts < max_attempts)
    PROCESSING --> FAILED : permanent error OR attempts >= max_attempts
    RETRY_WAIT --> PROCESSING : worker_reclaim
    RETRY_WAIT --> CANCELLED : POST /jobs/{id}/cancel
    FAILED --> QUEUED : POST /jobs/{id}/retry
```
*(Review state lives independently on `scans.review_status`: `NOT_REQUESTED | PENDING_REVIEW | IN_REVIEW | REVIEWED | REOPENED`.)*

## 3. Transactional Outbox, Idempotency & Backpressure
1. **Transactional Outbox (`apps/api/app/scans/router.py:211-238`, `apps/api/app/jobs/outbox.py`):** `Scan`, `ProcessingJob`, `JobEvent`, and `OutboxEvent` commit atomically in PostgreSQL. If Redis fails during upload, the API still succeeds `202 Accepted` and `_outbox_relay_loop()` (running every 3s inside FastAPI lifespan) retries unpublished outbox rows (`FOR UPDATE SKIP LOCKED`, exponential backoff capped at 60s). Delivery guarantee is **at-least-once** (NOT falsely claimed as exactly-once).
2. **Idempotency (`apps/api/app/scans/router.py:67-90`):** Clients send `Idempotency-Key` header (`<= 128 chars`). Scoped uniquely by `(organization_id, user_id, operation, key)` with payload SHA-256 fingerprint: identical payload returns cached `202` without re-queuing; mismatched payload returns **`409 IDEMPOTENCY_CONFLICT`**.
3. **Backpressure (`apps/api/app/scans/router.py:93-105`):** Enforces `MAX_ACTIVE_JOBS_PER_ORG = 25` (`QUEUED`, `PROCESSING`, `RETRY_WAIT`). Excess uploads return HTTP **`429 QUEUE_CAPACITY_EXCEEDED`** with `Retry-After: 10`.
4. **Lease Heartbeat & Stale-Job Crash Recovery (`apps/worker/tasks.py:42-157`):** Background daemon thread updates Redis `eci_worker:heartbeat` (TTL 45s) every 10s and executes `recover_stale_jobs(db)` to reclaim `PROCESSING` jobs whose `lease_expires_at < now()`.
   - **Verification Distinction:** Stale-lease recovery logic is **VERIFIED** via simulated expired lease timestamp in `tests/platform/integration/test_worker_and_sse.py:165-179`; killing an active `SIGKILL` MPS worker process mid-LIME under load was **NOT separately tested** beyond unit/simulated-lease verification.

## 4. Server-Sent Events (SSE) & Reconnection
- **Why SSE over WebSockets:** Progress is strictly unidirectional server-to-browser stage updates over standard HTTP, reusing `HttpOnly` cookie auth cleanly without bi-directional socket complexity or load-balancer upgrade issues.
- **Implementation (`apps/api/app/jobs/router.py:194-318`):**
  1. Authenticates user + checks `ProcessingJob.organization_id == auth.organization.id` (`404` otherwise).
  2. Reads `Last-Event-ID` header (or `since_seq` query) and immediately replays all persisted `JobEvent` rows from PostgreSQL where `seq > start_after_seq`.
  3. Subscribes to Redis Pub/Sub `job_events:{job_id}` for instant wakeup (falling back to 0.8s DB polling if Redis Pub/Sub fails) and emits `: heartbeat` comments every ~8s.
  4. Automatically emits `STREAM_END` and closes stream once job hits terminal state (`COMPLETED`, `FAILED`, `CANCELLED`).
  5. Progress percentages shown in UI are **strictly stage-based** (`stages_completed / 8 * 100`), never fabricated ETA estimates.
