# 03 — Complete Codebase Map & File Inventory

## 1. Cleaned Repository Structure (Excluding Binaries, Datasets, Secrets & Build Caches)
```text
CAPSTONE PROJECT/
├── .env.example                     # Sanitized env config template
├── .github/workflows/ci.yml         # CI pipeline (Ruff, pytest unit, Next.js build/lint/vitest)
├── alembic.ini                      # Alembic migration configuration
├── pyproject.toml                   # Ruff lint configuration (py310)
├── requirements.txt                 # Research PyTorch/XAI dependency manifest
├── run_pipeline.py                  # Original research CLI entrypoint
├── README.md                        # Platform + Research overview & quickstart
├── configs/                         # [RESEARCH SOURCE OF TRUTH] Hyperparameters & MPS detect
├── data_pipeline/                   # [RESEARCH SOURCE OF TRUTH] Kermany loader, CLAHE, lungmask, splitter
├── models/                          # [RESEARCH SOURCE OF TRUTH] EfficientNet-B4 + AttentionGatedShortcutLoss
├── training/                        # [RESEARCH SOURCE OF TRUTH] Baseline & Mitigated trainers
├── xai_engine/                      # [RESEARCH SOURCE OF TRUTH] Grad-CAM, Fast-IG, GradientSHAP, LIME
├── eci_metrics/                     # [RESEARCH SOURCE OF TRUTH] Positive-support binarizer, sentinels, ECI v2
├── evaluation/                      # [RESEARCH SOURCE OF TRUTH] Comparative study & publication plots
├── demo_app/app.py                  # [LEGACY RESEARCH DEMO] Standalone Streamlit app (preserved)
├── src/                             # [ARCHIVAL LEGACY] Pre-modularization research scripts (do not use in platform)
├── platform_shared/                 # Shared platform config, ORM, security, storage, policy, cache, LLM adapter
├── apps/
│   ├── api/app/                     # FastAPI modular monolith (auth, scans, jobs, outbox, reviews, models, admin, health)
│   ├── worker/                      # Independent Celery solo worker + ResearchEngineAdapter
│   └── web/src/                     # Next.js 15 TypeScript App Router UI (13 implemented app routes + API client)
├── migrations/                      # Alembic env & initial_schema (17 PostgreSQL tables)
├── infrastructure/                  # Dockerfiles (api, worker, web) & compose.yaml
├── scripts/                         # Check, setup, start, stop, status, test, seed, db bootstrap, reset
├── tests/                           # 15 research unittest tests + 11 platform pytest tests + E2E + Locust
├── docs/                            # engineering/, architecture/, knowledge_transfer/
├── paper/                           # IEEE LaTeX manuscript (main.tex + Overleaf package)
└── project_docs/                    # Historical research milestone reports & PDF
```

## 2. Module-by-Module Technical Inventory

### A. `platform_shared/` (Shared Contract Layer — Zero PyTorch Imports)
| File | Key Symbols & Signatures | Responsibility & Side Effects | Source Ref |
|---|---|---|---|
| `config.py` | `Settings` dataclass, `get_settings() -> Settings` | Loads `.env` safely via `os.environ.setdefault`; caches immutable settings. Never logs secrets. | `platform_shared/config.py:42-104` |
| `database.py` | `Base`, `get_engine()`, `get_session_factory()`, `get_db()`, `session_scope()` | SQLAlchemy 2.0 Postgres pool (`pool_size=10`, `max_overflow=10`, `pool_pre_ping=True`). | `platform_shared/database.py:13-53` |
| `models.py` | `Organization`, `User`, `Membership`, `AuthSession`, `OtpChallenge`, `ModelVersion`, `PolicyVersion`, `Scan`, `ProcessingJob`, `JobEvent`, `AnalysisResult`, `XaiArtifact`, `ReviewRecord`, `AuditEvent`, `OutboxEvent`, `IdempotencyKey`, `LlmRun` | Authoritative 17-table relational schema with CHECK, UNIQUE, FK, and composite indexes. | `platform_shared/models.py:30-452` |
| `security.py` | `normalize_phone(raw_phone, default_region="IN") -> str`, `hash_password(pw) -> str`, `verify_password(pw, h) -> bool`, `generate_opaque_token`, `hash_token`, `constant_time_equals`, `sanitize_filename`, `redact_sensitive_fields` | Argon2id (`time_cost=2, memory_cost=65536`), E.164 normalization, SHA-256 token hashing, recursive log secret masking. | `platform_shared/security.py:29-89` |
| `storage.py` | `LocalPrivateStorage`, `UploadValidationError`, `StoredImageInfo` | Enforces `15 MB` & `25M` pixel limits, magic-byte check, Pillow `verify()` + RGB decode, canonical `org_{id}/scans/{uuid}.{ext}` path confinement, atomic `mkstemp` + `fsync` + `os.replace`. | `platform_shared/storage.py:44-169` |
| `policies.py` | `PolicyConfig`, `PolicyDecision`, `evaluate_policy(...) -> PolicyDecision` | Deterministic rule engine checking non-finite evidence, missing methods, fallback mask notice, low ECI, corner penalty, low lung overlap. | `platform_shared/policies.py:37-194` |
| `cache_keys.py` | `compute_xai_config_hash(...)`, `build_analysis_cache_key(...) -> str` | Builds SHA-256 cache identity across `(org_id, image_sha256, model_sha256, prep_ver, xai_hash, eci_ver, policy_id)`. | `platform_shared/cache_keys.py:11-39` |
| `llm_adapter.py` | `LlmEvidenceInput`, `LlmAuditOutput`, `CircuitBreaker`, `build_deterministic_summary`, `validate_llm_output_against_evidence`, `generate_evidence_summary` | Disabled by default; anonymized metric-only input; OpenAI-compatible client (`xAI`/`Groq`); forbidden-term + numeric-consistency validator; circuit breaker (3 failures -> 60s open). | `platform_shared/llm_adapter.py:29-269` |

### B. `apps/api/app/` (FastAPI Modular Monolith)
| File | Key Symbols & Routes | Responsibility |
|---|---|---|
| `main.py` | `create_app()`, `lifespan()`, `_outbox_relay_loop()` | Attaches CORS (`localhost:3000`), security headers (`nosniff`, `DENY`), correlation IDs, exception handlers, and 3s outbox dispatcher background loop. |
| `auth/router.py` | `POST /login`, `POST /logout`, `GET /me`, `POST /otp/request`, `POST /otp/verify`, `get_current_auth`, `verify_csrf`, `require_roles` | Rate-limited Argon2id login, `eci_session` HttpOnly cookie, DB session checks, CSRF verification, optional dev-only OTP (`DEV_OTP_ENABLED=false`). |
| `scans/router.py` | `POST /scans` (`202`), `GET /scans`, `GET /scans/{id}`, `GET /scans/{id}/analysis`, `GET /artifacts/{ref}` | Disk headroom guard, `Idempotency-Key` check (`409` on mismatch), active-job backpressure (`429`), storage quota check, private artifact byte streaming. |
| `jobs/router.py` & `jobs/outbox.py` | `GET /jobs`, `GET /jobs/{id}`, `POST /jobs/{id}/retry`, `POST /jobs/{id}/cancel`, `GET /jobs/{id}/events`, `dispatch_pending_outbox` | Outbox Celery dispatch with backoff, org-scoped job controls, SSE streaming from `job_events` + Redis Pub/Sub with `Last-Event-ID` replay. |
| `reviews/router.py` | `GET /reviews`, `GET /reviews/{scan_id}`, `POST /scans/{scan_id}/reviews` | Reviewer/Admin queue read; **Reviewer-only** submission enforcing `expected_version` optimistic concurrency lock (`409` on conflict). |
| `model_registry/router.py` | `GET /models`, `POST /models/{id}/activate` | Lists model & policy metadata; Admin-only SHA-256 verification & model activation (preserves pinning on existing jobs). |
| `admin/router.py` & `observability/router.py` | `GET /admin/users`, `PATCH /admin/users/{id}/role`, `GET /admin/audit`, `GET /admin/metrics`, `GET /health/live`, `GET /health/ready` | Org user role updates (self-demotion blocked), append-only audit feed, live Postgres+Redis metrics + worker heartbeat, liveness/readiness probes. |

### C. `apps/worker/` (Independent Native MPS AI Worker)
- `celery_app.py`: Celery `eci_trustops_worker`, queue `eci_inference`, `task_acks_late=True`, `worker_concurrency=1` (`--pool=solo`).
- `research_adapter.py`: `ResearchEngineAdapter` (`load_model` with SHA-256 + `weights_only=True`, `preprocess`, `predict`, `generate_lung_mask`, `explain`, `calculate_eci`). Enforces max 1 model loaded on MPS memory.
- `tasks.py`: `process_scan_job` task, `_execute_job_pipeline`, `recover_stale_jobs` (`lease_expires_at` reaper), `_on_worker_ready` Redis heartbeat daemon (`eci_worker:heartbeat`).

### D. Source-of-Truth Clarification & Dead/Unused Audit
- **`src/` vs Modular Engine:** `src/` is pre-refactor archival code (`eci_v2.py` contains the old unfixed `top_k_binary_mask`). **Not imported by platform or `run_pipeline.py` primary path.**
- **`demo_app/app.py`:** Preserved Streamlit demo (`275` lines); runs independently via `streamlit run demo_app/app.py`.
- **`apps/api/app/auth/router.py` `DisabledWhatsAppOtpProvider` & `DevelopmentOtpProvider`:** Intentional optional OTP adapters; `DisabledWhatsAppOtpProvider` raises `RuntimeError` if called (unconfigured/unpaid).
- **Root utility scripts:** `build_milestone2_pdf.py` and `generate_milestone2_diagrams.py` are standalone Milestone-2 academic PDF generators, unrelated to TrustOps runtime.
