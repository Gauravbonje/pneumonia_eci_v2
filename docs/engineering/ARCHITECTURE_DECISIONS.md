# ECI TrustOps — Architecture Decision Records (ADRs)

## ADR-001: Modular Monolith API + Independent Single-Process MPS Worker
- **Context:** The existing research engine runs PyTorch `EfficientNet-B4`, Captum IG/SHAP, and LIME on Apple Silicon MPS (`13.59s` measured per full 4-XAI pass). Running inference inside HTTP request handlers blocks FastAPI; splitting into 10 microservices adds operational overhead and latency on a single 16GB M2 laptop.
- **Decision:** Deploy a **FastAPI Modular Monolith** (auth, organizations, scans, jobs, reviews, model_registry, audit, observability, policies, storage, llm) paired with an **independent Celery/Redis worker running `--pool=solo --concurrency=1`** natively on macOS.
- **Trade-offs & Recovery:** Celery `prefork` breaks macOS MPS contexts and risks OOM on 16GB UMA. `solo` pool guarantees safe MPS memory reuse and bounded concurrency; horizontal scaling is deferred to multi-node GPU workers in future deployment.

## ADR-002: Opaque Server-Side Sessions in HttpOnly Cookies + CSRF Double-Submit Header
- **Context:** Browser clients face XSS token-theft risks if JWTs are stored in `localStorage`. Dual JWT+session stacks add unnecessary complexity.
- **Decision:** Issue cryptographically random opaque session tokens (`secrets.token_urlsafe(32)`), store **only their SHA-256 hash** in `auth_sessions` in PostgreSQL, deliver the cookie as `HttpOnly`, `SameSite=Lax`, `Path=/` (`Secure` enabled in HTTPS mode), and pair state-changing requests (`POST/PUT/PATCH/DELETE`) with an explicit CSRF token header (`X-CSRF-Token`) bound to the session.
- **Trade-offs:** Instant server-side revocation on logout/admin action and zero token leakage via JS, at the cost of one fast indexed lookup (or Redis session check) per request.

## ADR-003: PostgreSQL 16 + Alembic Migrations + Transactional Outbox
- **Context:** Creating a job row in PostgreSQL and publishing to Redis as two uncoordinated steps risks orphaned jobs if Redis fails momentarily.
- **Decision:** Use PostgreSQL 16 as the authoritative relational store with Alembic migrations (zero `create_all` in app startup). Every scan upload writes `scans`, `processing_jobs`, `idempotency_keys`, and `outbox_events` in one ACID transaction. A lightweight outbox dispatcher publishes pending events to Redis/Celery and marks `published_at`.
- **Trade-offs:** Achieves at-least-once delivery without dual-write data loss; idempotent worker writes via DB uniqueness constraints prevent duplicate `analysis_results`.

## ADR-004: Versioned Deterministic Policy Engine & Threshold Separation
- **Context:** `configs/base_config.py` uses `ECI_LOW_THRESHOLD = 0.45`, `ECI_HIGH_THRESHOLD = 0.70` with multiplicative `calculator.py`, whereas `paper/main.tex` cites `tau = 0.60`. On real test sample `person100_bacteria_482.jpeg`, multiplicative ECI measured `0.0333`.
- **Decision:** Preserve `eci_metrics/calculator.py` untouched. Model policies explicitly in `policy_versions` (`research_v2_default` preserving `0.45/0.70`, plus configurable corner penalty threshold e.g. `0.25`) so every job pins both `model_version_id` and `policy_version_id`. Never treat ECI as diagnostic truth.

## ADR-005: Version-Isolated SHA-256 Analysis Cache
- **Context:** Caching purely on image SHA-256 silently serves stale heatmaps when a model checkpoint, preprocessing version, or XAI setting changes, or leaks tenant data across organizations.
- **Decision:** Cache lookup key = `hash(organization_id, image_sha256, model_checkpoint_sha256, preprocessing_version, xai_config_hash, eci_version, policy_version_id)`. Authorization checks execute strictly before cache lookup. Failed/invalid runs are never cached.

## ADR-006: Optional Provider-Independent LLM Evidence Adapter with Deterministic Fallback
- **Context:** Showcase must work 100% offline/zero-cost without API keys, and external LLMs must never diagnose patients, receive raw X-rays/PII, or block jobs.
- **Decision:** LLM is disabled by default (`LLM_ENABLED=false`). When enabled, only anonymized numerical metrics + policy trigger codes (zero images, zero phone numbers, zero filenames) are sent through an OpenAI-compatible client (xAI/Groq) protected by timeout, retry cap, circuit breaker, Pydantic output validation, and deterministic metric verification. On any failure or validation mismatch, a deterministic template summary is persisted.

## ADR-007: Reusing `eci_v2` Conda Environment & Native Postgres/Redis for M2 Budget
- **Context:** Host SSD has `12 GiB` free (`94% used`), safety limit `>= 8 GiB` free.
- **Decision:** Install lightweight API/worker dependencies (`fastapi`, `sqlalchemy`, `alembic`, `psycopg`, `celery`, `redis`, `argon2-cffi`, `pytest`, `locust`) directly into `eci_v2` rather than creating a second PyTorch environment, and run Homebrew Postgres 16 + Redis natively during local showcase while supplying clean Dockerfiles/Compose for Profile B.
