# 20 — Architecture Decisions & Trade-Offs

Detailed rationale extracted from `docs/engineering/ARCHITECTURE_DECISIONS.md` and actual implementation.

| Decision | Selected Approach | Rejected Alternatives | Benefits | Drawbacks & Future Path |
|---|---|---|---|---|
| **Frontend Framework** | Next.js 15 + TypeScript + Tailwind | Keep Streamlit `demo_app/app.py` | Proper RBAC navigation, SSR/client hydration, cookie auth, SSE streaming | Slightly higher build overhead (`node_modules` ~180MB); Streamlit preserved as `demo_app/` |
| **Backend Style** | FastAPI Modular Monolith + 1 Async Worker | 10 Microservices / Sync Flask | Clean domain modules (`auth`, `scans`, `jobs`, `reviews`, `models`, `admin`), ACID single-DB joins, simple local startup | Shares Python process across API routers; can split heavy services if scale demands |
| **Database** | PostgreSQL 16 + Alembic | SQLite / NoSQL | True row-level locking (`FOR UPDATE SKIP LOCKED`), JSONB, UTC TZ timestamps, strict CHECK constraints | Requires Postgres service running; easily cloud-hosted via RDS/CloudSQL |
| **Queue & Recovery** | Celery (`--pool=solo`) + Redis + Transactional Outbox | Custom DB polling loop / Sync API | Prevents dual-write loss (`outbox_events`), handles burst uploads asynchronously (`202`) | Single-process `solo` pool serializes MPS compute (`conc=1`); scale horizontally on Linux GPU nodes |
| **Live Updates** | Server-Sent Events (SSE) + PG Replay + Redis PubSub | WebSockets / Aggressive Polling | Standard HTTP cookies work cleanly, native `Last-Event-ID` replay survives refresh | Unidirectional server-to-client only (sufficient for job progress) |
| **Auth Architecture** | Opaque `HttpOnly` Sessions + CSRF Header + Argon2id | `localStorage` JWT | Instant server-side revocation (`revoked_at`), zero JS XSS token theft | Requires indexed DB lookup per request |
| **AI Governance** | Deterministic Policy Engine + Optional Guarded LLM | LLM-driven triage / Multi-agent chatbot | Works offline at ₹0, 100% deterministic auditability, zero hallucinated clinical routing | Less conversational UX; future RAG/multimodal tools attach cleanly after policy gate |
| **Storage** | Private Local FS (`storage/`) + UUID keys + API streaming | Public `static/` mount / MinIO | Zero extra Docker RAM overhead on 16GB M2; strict org auth check per byte | Single-node disk bound; swap `LocalPrivateStorage` behind S3 adapter later |
| **Caching** | 7-dimension SHA-256 Cache Key (`org+img+model+prep+xai+eci+policy`) | Image-hash only cache | Zero stale-model heatmaps, zero cross-tenant leakage | Higher cache miss rate across config changes (intentional correctness priority) |
