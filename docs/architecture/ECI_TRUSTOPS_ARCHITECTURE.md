# ECI TrustOps — Complete System Architecture (HLD, LLD, Diagrams, Schema & API Contracts)

## 1. Functional Requirements (FR)
- **FR-01:** Multi-tenant organizations (`org-alpha`, `org-beta`) with strict row-level isolation.
- **FR-02:** Phone number + password authentication with Argon2id hashing and opaque HttpOnly sessions; distinct `operator`, `reviewer`, and `admin` roles (Admin has no automatic reviewer sign-off permission).
- **FR-03:** Secure radiograph upload (`POST /api/v1/scans`) supporting batch/single JPEG/PNG with magic-byte + pixel-bound validation, SHA-256 hashing, private filesystem storage, idempotency keys, and `202 Accepted` async job creation.
- **FR-04:** Redis/Celery async worker executing existing `EfficientNet-B4` + CLAHE + Lung Mask + 4-way XAI (`Grad-CAM`, `IG`, `SHAP`, `LIME`) + `ECI v2` via adapter, using Transactional Outbox and version-isolated cache.
- **FR-05:** Versioned deterministic Policy Engine evaluating `ECI v2`, corner penalty, lung overlap, and XAI status sentinels to emit `REVIEW_REQUIRED`, `NO_ADDITIONAL_FLAG`, `INSUFFICIENT_EVIDENCE`, or `ANALYSIS_INVALID`.
- **FR-06:** Server-Sent Events (`GET /api/v1/jobs/{id}/events`) with auth, org-check, replay via `Last-Event-ID`, and polling fallback.
- **FR-07:** Human research review workflow (`PENDING_REVIEW`, `IN_REVIEW`, `REVIEWED`, `REOPENED`) preserving original model output separately with optimistic concurrency control.
- **FR-08:** Model Registry supporting SHA-256 verification, smoke test validation, activation pinning, and rollback.
- **FR-09:** Optional provider-independent LLM evidence summary with strict Pydantic + numeric validation, circuit breaker, and deterministic fallback.
- **FR-10:** Append-only audit events, structured correlation ID logging, `/health/live`, `/health/ready`, and live operational metrics dashboard.

## 2. Non-Functional Requirements (NFR)
- **NFR-01 (Non-blocking API):** Upload API responds with `202 Accepted` without waiting for PyTorch MPS inference.
- **NFR-02 (Resource Bounds):** M2 MPS worker concurrency = `1`, image max = `15 MB` / `25M pixels`, disk headroom `>= 8 GiB`.
- **NFR-03 (Security & Privacy):** Zero secrets in client bundle or logs; zero raw images sent to external LLM; strict BOLA/tenant isolation.
- **NFR-04 (Fault Tolerance):** Stale worker lease recovery; transactional outbox recovery after Redis outage; LLM failure never fails AI job.

---

## 3. System Diagrams

### 3.1 High-Level Design (HLD) & Component Diagram
```mermaid
flowchart LR
    Browser["Next.js Web Client (:3000)"] -->|HTTPS/HTTP + HttpOnly Cookie + CSRF| API["FastAPI Modular Monolith (:8000)"]
    API --> PG[(PostgreSQL 16 :5432)]
    API --> FS["Private Artifact Storage (storage/)"]
    API -->|Poll / Dispatch| Outbox["Outbox Dispatcher"]
    Outbox -->|Enqueue Task| Redis[(Redis :6379)]
    Redis -->|SSE PubSub| API
    Redis --> Worker["Native MPS Worker (Celery Solo Pool)"]
    Worker --> PG
    Worker --> FS
    Worker --> Engine["Research Engine Adapter (configs, models, xai_engine, eci_metrics)"]
    Worker --> Policy["Deterministic Policy Engine"]
    Worker -.->|Optional, Disabled by Default| LLM["LLM Adapter + Circuit Breaker"]
```

### 3.2 Data Flow Diagram — Level 0 & Level 1
```mermaid
flowchart TD
    Op[Operator] -->|1. Auth + Radiograph| Web[Next.js Portal]
    Rev[Reviewer] -->|4. Review Decision & Notes| Web
    Adm[Admin] -->|5. Models, Users, Metrics| Web
    Web <-->|REST + SSE| TrustOps["ECI TrustOps Platform (FastAPI + Worker + PG + Redis)"]
    TrustOps -->|Read-Only Numerical Audit| OptLLM[Optional External LLM]
```

```mermaid
flowchart TD
    Upload[1.0 Upload & Validate] -->|Metadata + Scan Row| DB[(PostgreSQL)]
    Upload -->|Raw Binary| Store[Private Storage]
    Upload -->|Outbox Event| Dispatch[2.0 Outbox Dispatcher]
    Dispatch -->|Task ID| Queue[(Redis Queue)]
    Queue --> Infer[3.0 Research Engine Adapter]
    Infer -->|Pred + 4 XAI + ECI| Policy[4.0 Policy Engine]
    Policy -->|Artifacts + Metrics| DB
    Policy -->|Verified Numbers| OptLLM[5.0 Optional LLM Summary]
    OptLLM --> DB
    DB --> Review[6.0 Research Review & Audit]
    DB --> SSE[7.0 SSE Progress & Observability]
```

### 3.3 Entity Relationship Diagram (ERD)
```mermaid
erDiagram
    organizations ||--o{ memberships : has
    users ||--o{ memberships : holds
    users ||--o{ auth_sessions : owns
    organizations ||--o{ scans : isolates
    scans ||--o{ processing_jobs : executes
    processing_jobs ||--o{ job_events : logs
    processing_jobs ||--o| analysis_results : produces
    analysis_results ||--o{ xai_artifacts : stores
    analysis_results ||--o{ llm_runs : summarizes
    scans ||--o{ review_records : reviewed_in
    model_versions ||--o{ processing_jobs : pinned_to
    policy_versions ||--o{ processing_jobs : pinned_to
    organizations ||--o{ audit_events : audits
    organizations ||--o{ idempotency_keys : deduplicates
    processing_jobs ||--o{ outbox_events : dispatches
```

### 3.4 Upload-to-Analysis & Worker Recovery Sequence Diagrams
```mermaid
sequenceDiagram
    actor Operator
    participant Web as Next.js UI
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Redis as Redis
    participant Worker as MPS Worker

    Operator->>Web: Select X-Ray & Upload
    Web->>API: POST /api/v1/scans (Cookie + X-CSRF-Token + Idempotency-Key)
    API->>API: Magic byte + Pillow bomb verify + SHA-256
    API->>DB: TX[Insert scan, job(QUEUED), outbox_event, audit_event]
    API-->>Web: 202 Accepted (scan_id, job_id)
    API->>Redis: Dispatch outbox event
    Web->>API: GET /api/v1/jobs/{id}/events (SSE)
    Worker->>DB: Claim job atomically + start heartbeat lease
    Worker->>Worker: CLAHE -> EfficientNet -> LungMask -> 4 XAI -> ECI -> Policy
    Worker->>DB: TX[Save analysis_results, artifacts, job(COMPLETED), review_state]
    Worker->>Redis: Publish SSE stage events
    API-->>Web: SSE event: COMPLETED
```

```mermaid
sequenceDiagram
    participant W1 as Crashed Worker
    participant DB as PostgreSQL
    participant Reaper as Stale Lease Reaper
    participant W2 as Healthy Worker

    W1->>DB: Job=PROCESSING, lease_expires_at=T+120s
    Note over W1: Unexpected process crash
    Reaper->>DB: Scan PROCESSING where lease_expires_at < NOW()
    alt attempts < max_attempts
        Reaper->>DB: Transition to RETRY_WAIT -> re-emit outbox event
        W2->>DB: Reclaim job safely via attempt check
    else attempts >= max_attempts
        Reaper->>DB: Transition to FAILED (WORKER_CRASH_EXHAUSTED)
    end
```

### 3.5 Job State Machine & Review Workflow State Machine
```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> PROCESSING : worker_claim
    QUEUED --> CANCELLED : user_cancel
    PROCESSING --> COMPLETED : artifacts_persisted
    PROCESSING --> RETRY_WAIT : transient_error_or_stale_lease
    PROCESSING --> FAILED : permanent_error_or_retries_exhausted
    RETRY_WAIT --> PROCESSING : worker_reclaim
    FAILED --> QUEUED : authorized_retry
```

```mermaid
stateDiagram-v2
    [*] --> NOT_REQUESTED
    [*] --> PENDING_REVIEW : policy_flag_or_requested
    PENDING_REVIEW --> IN_REVIEW : reviewer_claim
    IN_REVIEW --> REVIEWED : submit_decision
    REVIEWED --> REOPENED : admin_or_reviewer_reopen
    REOPENED --> IN_REVIEW : reviewer_claim
```

### 3.6 Deployment Architecture (Profiles A & B)
```mermaid
flowchart TB
    subgraph "Profile A: Native macOS M2 Showcase (Primary)"
        A1[Next.js Dev/Prod :3000] --> A2[FastAPI Uvicorn :8000]
        A2 --> A3[Homebrew PostgreSQL 16 :5432]
        A2 --> A4[Homebrew Redis :6379]
        A5[Native Celery Solo Worker + MPS GPU] --> A3
        A5 --> A4
    end
    subgraph "Profile B: Containerized Compose (Portable CPU)"
        B1[web container] --> B2[api container]
        B2 --> B3[postgres:16-alpine]
        B2 --> B4[redis:7-alpine]
        B5[worker container CPU] --> B3
        B5 --> B4
    end
```

---

## 4. Core API Contracts (v1)
All protected endpoints return JSON `{ "detail": ..., "error_code": ..., "request_id": ... }` on error and enforce `organization_id` scoping + RBAC.
- `POST /api/v1/auth/login` -> `{ phone, password }` -> Sets `HttpOnly` session cookie + returns `{ user, organization, role, csrf_token }`.
- `POST /api/v1/auth/logout` -> Revokes current session in `auth_sessions`, clears cookie.
- `GET /api/v1/auth/me` -> Returns current session user, org, role, fresh `csrf_token`.
- `POST /api/v1/scans` -> Multipart `file` + optional `fast_mode` + optional `Idempotency-Key` header -> `202 Accepted` `{ scan_id, job_id, status, status_url, cache_hit }`.
- `GET /api/v1/scans` -> Paginated scans list (`limit`, `offset`, `status`, `review_status`).
- `GET /api/v1/scans/{id}` -> Scan + latest job + review summary.
- `GET /api/v1/scans/{id}/analysis` -> Full ECI breakdown, probability, lung mask source, policy output, XAI artifact URLs, optional LLM summary.
- `GET /api/v1/jobs`, `GET /api/v1/jobs/{id}`, `POST /api/v1/jobs/{id}/retry`, `POST /api/v1/jobs/{id}/cancel`.
- `GET /api/v1/jobs/{id}/events` -> `text/event-stream` SSE with `Last-Event-ID` replay from `job_events`.
- `GET /api/v1/artifacts/{id}` -> Authorized streaming/file response (`X-Content-Type-Options: nosniff`).
- `GET /api/v1/reviews`, `GET /api/v1/reviews/{id}`, `POST /api/v1/scans/{id}/reviews` -> Reviewer-only submission with `expected_version` optimistic lock.
- `GET /api/v1/models`, `POST /api/v1/models/{id}/activate` -> Admin-only checkpoint verification + activation + audit.
- `GET /api/v1/admin/users`, `GET /api/v1/admin/audit`, `GET /api/v1/admin/metrics` -> Admin-only tenant-scoped endpoints.
- `GET /health/live`, `GET /health/ready` -> Liveness and Postgres+Redis readiness probes.
