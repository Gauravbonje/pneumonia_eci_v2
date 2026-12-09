# 04 — System Architecture (HLD)

## 1. Architectural Classification
ECI TrustOps is an **Application-Decoupled Modular Monolith + Independent Async AI Worker** (NOT microservices, and NOT monolithic Streamlit).
- **Process 1 (`web`):** Next.js 15 TypeScript SPA/SSR client (`:3000`).
- **Process 2 (`api`):** FastAPI modular monolith (`:8000`) owning HTTP auth, validation, RBAC, storage ingestion, transactional DB writes, 3-second outbox relay loop, and SSE streaming. Imports zero PyTorch/Captum/LIME libraries.
- **Process 3 (`worker`):** Independent Celery worker (`--pool=solo --concurrency=1`, queue `eci_inference`) running natively on macOS Apple Silicon MPS to avoid container MPS isolation and 16GB UMA OOM.
- **Process 4 (`postgres`):** Homebrew PostgreSQL 16 (`:5432`) storing authoritative relational state (`eci_trustops` & `eci_trustops_test`).
- **Process 5 (`redis`):** Homebrew Redis (`:6379`) serving login rate-limits (`db 0`), Celery broker (`db 1`), Celery backend (`db 2`), SSE Pub/Sub (`job_events:{job_id}`), and worker heartbeat (`eci_worker:heartbeat`).

## 2. Container & Trust Boundaries Diagram
```mermaid
flowchart LR
    subgraph "Trust Zone 1: Untrusted Browser"
        Browser["Next.js Client (:3000)\nIn-memory CSRF token\nHttpOnly eci_session cookie"]
    end

    subgraph "Trust Zone 2: API Control Plane"
        API["FastAPI Modular Monolith (:8000)\nCORS allowlist | Security headers\nAuth | RBAC | Org Scoping"]
        Outbox["Asyncio Outbox Relay (3s loop)\napps/api/app/main.py"]
    end

    subgraph "Trust Zone 3: Private Data & Queue"
        PG[(PostgreSQL 16 :5432\n17 Tables | Alembic)]
        Redis[(Redis :6379\nBroker + PubSub + RateLimit)]
        Storage["Private Storage (storage/)\nUUID keys | Path-confined"]
    end

    subgraph "Trust Zone 4: Compute Worker (MPS)"
        Worker["Celery Solo Worker (conc=1)\napps/worker/tasks.py"]
        Engine["ResearchEngineAdapter\nEfficientNet-B4 + 4 XAI + ECI v2"]
        Policy["Deterministic Policy Engine\nplatform_shared/policies.py"]
    end

    subgraph "Trust Zone 5: Optional External (Default Disabled)"
        LLM["xAI / Groq OpenAI-Compatible API\nMetrics-Only JSON | Circuit Breaker"]
    end

    Browser -->|REST + Cookies + X-CSRF-Token| API
    Browser -->|EventSource SSE + Cookies| API
    API -->|ACID TX + Row Locks| PG
    API -->|Magic-byte verified IO| Storage
    API --> Outbox
    Outbox -->|send_task| Redis
    Redis -->|Consume| Worker
    Worker -->|Publish stage events| Redis
    Redis -->|PubSub wakeup| API
    Worker -->|Atomic state + results| PG
    Worker -->|Read raw / write PNG overlays| Storage
    Worker --> Engine
    Engine --> Policy
    Worker -.->|LLM_ENABLED=false default| LLM
```

## 3. Component Failures & Blast Radius
- **Next.js (`web`) crashes:** API, Worker, Postgres, Redis continue executing queued jobs; browser reconnects SSE via `Last-Event-ID`.
- **Redis temporarily down:** `POST /api/v1/scans` commits `scans` + `processing_jobs` + `outbox_events` in PostgreSQL and returns `202`; when Redis recovers, `_outbox_relay_loop` dispatches pending events. Rate limiter degrades to local in-memory fallback (`apps/api/app/core/rate_limit.py`).
- **Worker dies mid-inference:** Job stays `PROCESSING` until `lease_expires_at` (`180s`), after which `recover_stale_jobs()` moves it to `RETRY_WAIT` (with outbox re-enqueue) or `FAILED` (`WORKER_CRASH_RETRY_EXHAUSTED`).
- **External LLM unreachable / disabled:** `generate_evidence_summary()` returns deterministic template `LlmAuditOutput` (`DISABLED_FALLBACK` / `PROVIDER_ERROR_FALLBACK` / `CIRCUIT_OPEN_FALLBACK`); core job always succeeds.
- **PostgreSQL unavailable:** `/health/ready` returns `503` (`postgres: down`); no unpersisted job illusions.
