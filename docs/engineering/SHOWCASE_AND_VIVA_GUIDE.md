# ECI TrustOps — Showcase Guide, Engineering Report & Viva Preparation

## 1. 6–8 Minute Live Showcase Script
1. **Login as Operator (30s):** Open `http://localhost:3000/login`, sign in using Operator credentials from `.demo_credentials.local.json`. Point out HttpOnly cookie session + CSRF + organization tenant scoping (`org-alpha`).
2. **Upload Public Radiograph & Asynchronous Dispatch (45s):** Navigate to **Upload Scan**, pick `data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg`, click Submit. Highlight instant `202 Accepted` return, transactional outbox + Redis dispatch, and live stage-based SSE progress (`PREPROCESSING -> INFERENCE -> LUNG_MASK -> 4 XAI -> ECI -> POLICY`).
3. **Inspect Multi-Method XAI & ECI Workspace (60s):** Open the completed scan workspace. Toggle between `gradcam_overlay`, `ig_overlay`, `shap_overlay`, `lime_overlay`, and `lung_mask` with interactive opacity slider. Explain why ECI audits attribution agreement rather than claiming clinical diagnostic truth.
4. **Human Research Review Workflow (45s):** Sign out, sign in as **Reviewer**, open `/reviews`, inspect the flagged case, submit a research decision (`EXPLANATION_UNRELIABLE` + notes), and show persisted versioned review history without overwriting original model predictions.
5. **Security & Separation of Duties Demo (30s):** Note that Operator cannot access `/reviews` or `/admin/metrics`, Admin cannot submit clinical reviews, and Tenant B cannot read Tenant A scans (`404`).
6. **Observability, Model Registry & LLM Fallback (45s):** Sign in as **Admin**, open **Model Registry** (SHA-256 pinned checkpoints), **System Observability** (live worker heartbeat, Redis status, queue depth, cache hit rate, measured runtime p50/p95), and **Audit Trail** (`REVIEW_SUBMITTED`, logins, uploads). Explain that `LLM_ENABLED=false` uses deterministic template summaries by default and falls back cleanly on external outage.

---

## 2. Interview & Viva Questions (Grounded Strictly in Implemented Code)

1. **Why modular monolith + independent worker instead of 10 microservices?**  
   Avoids network serialization/deployment sprawl on single-host showcase while preserving strict process isolation between non-blocking FastAPI HTTP handlers and heavy PyTorch MPS compute (`apps/worker`).
2. **Why opaque server-side sessions in HttpOnly cookies instead of `localStorage` JWT?**  
   Prevents JS XSS token theft, enables instant server-side revocation via `auth_sessions.revoked_at`, and protects mutations with CSRF double-submit header validation (`X-CSRF-Token`).
3. **How is multi-tenant isolation enforced?**  
   Every domain query (`scans`, `jobs`, `reviews`, `artifacts`, `audit_events`, SSE) filters strictly by `organization_id` derived from the verified server-side session — never trusting client headers or UUIDs alone.
4. **What happens if Redis fails right after PostgreSQL saves a scan?**  
   `scans`, `processing_jobs`, and `outbox_events` commit in one ACID transaction. FastAPI's outbox relay loop retries pending `outbox_events` with exponential backoff until Redis recovers.
5. **What happens if the Celery worker crashes mid-inference?**  
   Worker sets `lease_expires_at` (`180s`). The stale-lease reaper (`recover_stale_jobs`) detects expired `PROCESSING` rows and transitions them to `RETRY_WAIT` (up to `max_attempts=3`) or `FAILED`.
6. **Why does Celery run `--pool=solo --concurrency=1` on Apple M2?**  
   macOS fork/prefork pools break Apple Metal (MPS) contexts and risk OOM on 16GB unified memory; `solo` safely reuses a single MPS model instance.
7. **How does caching avoid cross-tenant or stale-model bugs?**  
   `cache_key` hashes `(organization_id, image_sha256, model_checkpoint_sha256, preprocessing_version, xai_config_hash, eci_version, policy_version_id)`, and org auth runs before cache lookup.
8. **How is the optional LLM protected against hallucinations & outages?**  
   It receives only anonymized numerical JSON (zero raw images/PII), runs behind timeout (`10s`), retry cap, circuit breaker (opens after 3 failures), Pydantic + numerical grounding checks, and deterministic fallback templates.
9. **What are the documented limitations?**  
   (a) Prototype for research governance only, not clinically validated/approved; (b) `lungmask` R231 engages geometric ellipse fallback under NumPy 2.2.6 (`lung_mask_source` surfaced transparently); (c) Docker Linux containers run CPU worker profile because macOS Docker lacks Apple MPS; (d) Live external LLM & WhatsApp OTP providers remain optional/disabled by default unless configured.
