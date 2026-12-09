# ECI TrustOps — Complete Portable Knowledge Base (All Documentation + Machine Context + OpenAPI)

**Repository Branch:** `feature/eci-trustops-platform` | **Base Code Commit:** `3049042`
**Classification:** SHOWCASE READY | PRODUCTION-ORIENTED PROTOTYPE | NOT PRODUCTION CERTIFIED
**Security:** Sanitized package — zero credentials, zero passwords, zero API keys.

## Table of Contents
1. [00 READ ME FIRST](#section-01)
2. [01 PROJECT MASTER CONTEXT](#section-02)
3. [02 PROJECT HISTORY AND EVOLUTION](#section-03)
4. [03 COMPLETE CODEBASE MAP](#section-04)
5. [04 SYSTEM ARCHITECTURE HLD](#section-05)
6. [05 LOW LEVEL DESIGN](#section-06)
7. [06 DATABASE SCHEMA AND ERD](#section-07)
8. [07 API CONTRACTS](#section-08)
9. [08 FRONTEND AND USER EXPERIENCE](#section-09)
10. [09 AUTHENTICATION AUTHORIZATION SECURITY](#section-10)
11. [10 ASYNC PROCESSING AND DISTRIBUTED SYSTEMS](#section-11)
12. [11 AI ML RESEARCH ENGINE](#section-12)
13. [12 XAI AND ECI MATHEMATICAL FOUNDATIONS](#section-13)
14. [13 MODEL REGISTRY AND CACHING](#section-14)
15. [14 LLM INTEGRATION AND AI GUARDRAILS](#section-15)
16. [15 OBSERVABILITY AND AUDIT SYSTEM](#section-16)
17. [16 TESTING AND VERIFICATION EVIDENCE](#section-17)
18. [17 PERFORMANCE AND BENCHMARKS](#section-18)
19. [18 DEPLOYMENT AND INFRASTRUCTURE](#section-19)
20. [19 BUGS FAILURES AND LIMITATIONS](#section-20)
21. [20 ARCHITECTURE DECISIONS AND TRADEOFFS](#section-21)
22. [21 ACADEMIC REPORT SOURCE MATERIAL](#section-22)
23. [22 EVALUATION PPT SOURCE MATERIAL](#section-23)
24. [23 VIVA AND INTERVIEW KNOWLEDGE BASE](#section-24)
25. [24 FUTURE ROADMAP](#section-25)
26. [25 REQUIREMENTS TRACEABILITY MATRIX](#section-26)
27. [26 GLOSSARY AND CONCEPTS](#section-27)
28. [27 SOURCE EVIDENCE INDEX](#section-28)
29. [28 EXTERNAL AI HANDOVER](#section-29)
30. [29 MACHINE READABLE PROJECT CONTEXT](#section-30)
31. [30 VISUAL EVIDENCE INDEX](#section-31)
32. [openapi sanitized](#section-32)

---

<a id="section-01"></a>

# ECI TrustOps — Complete Knowledge Transfer Package (`00_READ_ME_FIRST.md`)

**Revision Anchored:** Branch `feature/eci-trustops-platform`, Commit `3049042` (`2026-12-09`)  
**Security Status:** Sanitized package — contains zero `.env` secrets, zero database passwords, zero API keys, zero demo login passwords, and zero private host files.

## What This Package Contains
This directory (`docs/knowledge_transfer/`) is a self-contained, evidence-verified repository intelligence transfer designed for external engineering assistants, capstone evaluators, and future maintainers without direct filesystem access to the host MacBook.

### Fast Navigation
1. **Start With Context:** `01_PROJECT_MASTER_CONTEXT.md` (identity, 5-level explanations, clinical boundaries) & `28_EXTERNAL_AI_HANDOVER.md` (rules for external AI assistants).
2. **All-in-One Single-File Knowledge Base:** `ECI_TRUSTOPS_COMPLETE_KNOWLEDGE_BASE.md` (combines full substantive details from documents `01`–`30` into one portable file).
3. **Architecture & Code:** `03_COMPLETE_CODEBASE_MAP.md` through `15_OBSERVABILITY_AND_AUDIT_SYSTEM.md`, backed by `openapi_sanitized.json` (`25` paths) and `source_snapshot/` (`104` sanitized source files).
4. **AI Research vs Product Reconciliation:** `11_AI_ML_RESEARCH_ENGINE.md` and `12_XAI_AND_ECI_MATHEMATICAL_FOUNDATIONS.md` explicitly reconcile implemented code (`eci_metrics/calculator.py`), paper formulations (`paper/main.tex`), `fast_xai` behavior (`evaluation/compare_models.py`), and `lungmask` NumPy uint8 fallback (`data_pipeline/preprocessing.py`).
5. **Verification, Benchmarks & Limitations:** `16_TESTING_AND_VERIFICATION_EVIDENCE.md`, `17_PERFORMANCE_AND_BENCHMARKS.md`, `19_BUGS_FAILURES_AND_LIMITATIONS.md`, and `30_VISUAL_EVIDENCE_INDEX.md`.
6. **Academic & Interview Deliverables:** `21_ACADEMIC_REPORT_SOURCE_MATERIAL.md`, `22_EVALUATION_PPT_SOURCE_MATERIAL.md`, `23_VIVA_AND_INTERVIEW_KNOWLEDGE_BASE.md`, `29_MACHINE_READABLE_PROJECT_CONTEXT.json`.

## Strict Honesty Classification Legend
- **VERIFIED:** Implemented and backed by observed execution/test output on branch `feature/eci-trustops-platform`.
- **IMPLEMENTED:** Source code exists, execution verification is incomplete.
- **PARTIALLY VERIFIED:** Core behavior verified, specific paths/targets remain unverified (e.g., Docker Compose validated but full container image build deferred; LLM verified via mocks, live external key pending).
- **DEFERRED / PROPOSED:** Explicitly outside current release (Medical RAG, paid WhatsApp OTP, DICOM viewer, active learning retraining).

---

<a id="section-02"></a>

# 01 — Project Master Context

## 1. Official Identity & Academic Metadata
- **Product Name:** ECI TrustOps
- **Full Title:** *ECI TrustOps: An Explainable AI Governance and Human-in-the-Loop Medical Imaging Platform*
- **Underlying Research Title:** *Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework with Differentiable Attention Regularization for Trustworthy Pneumonia Detection* `[SOURCE: paper/main.tex, line 23]`
- **Course / Group / Institution:** Course `CSET400C`, Group `G375`, Department of Computer Science and Engineering, Bennett University, Greater Noida, India (`2026` academic year).
- **Verified Contributors Across Repository Artifacts:**
  - `paper/main.tex` (lines 25–43) & `project_docs/INITIAL_REPOSITORY_AUDIT.md` (lines 6–7): **Gaurav Yadav**, **Chinmay Chakraborty**, Project Supervisor **Dr. Sunil Kumar**.
  - Early `README.md` (commit `b3d6564`): **Gaurav Yadav**, **Chinmay Chakraborty**, **Ritik Raj** (Batch 2023–2027).
- **Release Classification:** **SHOWCASE READY** & **PRODUCTION-ORIENTED PROTOTYPE** — strictly **NOT PRODUCTION CERTIFIED** for clinical healthcare use.

## 2. Problem Statements (Research + Engineering)
- **Research Problem:** CNNs trained on chest radiographs (e.g., Kermany Pediatric CXR) frequently achieve high internal AUROC (`> 0.99`) by exploiting non-pathological shortcuts (corner laterality markers `"L"`/`"R"`, border padding), while single post-hoc XAI methods (Grad-CAM, IG, GradientSHAP, LIME) spatially disagree and conventional percentile binarization collapses on sparse focal lesions. `[SOURCE: paper/main.tex, lines 56–79]`
- **Engineering Product Problem:** A research script or single-process Streamlit app cannot serve multi-tenant clinical research teams, verify uploaded image integrity, enqueue concurrent scans without HTTP blocking, recover from worker crashes, version checkpoints cryptographically, isolate cached results, enforce RBAC & separation of duties, or audit human reviews. `[SOURCE: docs/architecture/ECI_TRUSTOPS_ARCHITECTURE.md, section 1]`

## 3. Intended Users, Non-Goals & Clinical Boundaries
- **Users (Synthetic Multi-Tenant Roles):**
  1. `operator`: Uploads validated scans, monitors asynchronous SSE jobs, inspects completed analyses within own organization.
  2. `reviewer`: Accesses policy-prioritized review queue, inspects XAI overlays and lung masks, submits versioned research review decisions without mutating original model predictions.
  3. `admin`: Manages organization user roles, inspects append-only audit logs and system telemetry, activates SHA-256 verified models (`ModelVersion`), **explicitly denied** reviewer sign-off permissions (separation of duties). `[SOURCE: apps/api/app/reviews/router.py, submit_review, line 118]`
- **Strict Non-Goals & Clinical Boundaries:** Does **not** diagnose patients, recommend medication/treatment, claim FDA/CDSCO/CE-MDR approval, claim HIPAA/GDPR/DPDP compliance, treat ECI as diagnostic truth, or send raw X-rays/PII to external LLMs.

## 4. Five-Level Explanations
1. **One-Sentence:** ECI TrustOps is a multi-tenant AI governance platform that wraps a chest X-ray EfficientNet-B4 research engine with 4-method XAI consensus auditing, deterministic policy flagging, asynchronous Redis/MPS job processing, and human-in-the-loop review.
2. **30-Second:** Instead of blindly trusting an X-ray pneumonia classifier, ECI TrustOps runs four independent XAI explainers (`Grad-CAM`, `Integrated Gradients`, `GradientSHAP`, `LIME`), measures their spatial agreement and peripheral corner shortcut reliance (`ECI v2`), and routes flagged cases into a secure multi-tenant PostgreSQL/Next.js/FastAPI review queue backed by a native Apple Silicon MPS Celery worker and append-only audit trail.
3. **2-Minute:** Covers decoupled 3-process architecture (Next.js `:3000`, FastAPI modular monolith `:8000`, Celery `--pool=solo` MPS worker), opaque HttpOnly cookie auth + CSRF + tenant isolation, Transactional Outbox + Idempotency keys, `ResearchEngineAdapter` reusing verified checkpoints without rewriting PyTorch research math, version-isolated caching, deterministic policy triage independent of any LLM, and optional guarded LLM summary with circuit breaker.
4. **5-Minute Technical:** Walks request trace `POST /api/v1/scans` (magic-byte + 25M pixel-bomb check, SHA-256, `202 Accepted` + ACID outbox) -> Redis dispatch -> MPS worker atomic `SELECT ... FOR UPDATE` lease + cache check -> 4 XAI PNG generation -> `compute_eci_v2` -> `evaluate_policy` -> Redis Pub/Sub + PostgreSQL `job_events` SSE replay -> Reviewer optimistic lock (`expected_version`) -> Admin SHA-256 model activation & observability.
5. **Comprehensive Engineering:** Complete architectural, database (`17` tables), security (`22` mapped threats), mathematical, and empirical evidence breakdown documented in files `04`–`20`.

## 5. How ECI TrustOps Differs From Typical Alternatives
- **vs. Basic Pneumonia Classifier:** Audits *where* and *how consistently* 4 distinct XAI paradigms attend, rather than emitting an unverified sigmoid probability.
- **vs. Streamlit ML Demo:** Decouples Next.js UI, FastAPI auth/control plane, PostgreSQL ACID state, Redis async queue, and MPS worker (`demo_app/app.py` preserved separately as legacy demo).
- **vs. LLM Chatbot:** Core classification, XAI, ECI, and policy decisions are 100% deterministic and offline-capable (`LLM_ENABLED=false` default); optional LLM only narrates sanitized metrics inside strict validation + circuit breaker guardrails.

---

<a id="section-03"></a>

# 02 — Complete Project History and Evolution

Evidence compiled strictly from Git commit log (`git log`), `src/`, modular packages, `project_docs/`, and `docs/engineering/`.

| Sequence / Timestamp | Milestone | Observed Changes & Artifacts | Evidence | Outcome / Status |
|---|---|---|---|---|
| **Stage 1** (`2026-05-08 11:19`, commit `7a33da2`) | Legacy Research Prototype (`src/`) | Monolithic `src/` pipeline (`config.py`, `dataset.py`, `preprocessing.py`, `model.py`, `train.py`, `eci_v2.py`, `xai_engine.py`, `evaluate.py`, `visualize.py`). `README.md` (`b3d6564`) reported legacy `AUROC: 0.9891`, `Acc: 94.77%`, `Mean CP: 0.3968`, `XAI_EVAL_LIMIT=10`. | Git commits `7a33da2`, `b3d6564`; `src/eci_v2.py` | **HISTORICAL:** Legacy `top_k_binary_mask` used unguarded `np.percentile` (`src/eci_v2.py` lines 51–57), causing percentile collapse on sparse maps. |
| **Stage 2** (Nov 2026, documented in `project_docs/INITIAL_REPOSITORY_AUDIT.md`, untracked prior to `8b4454c`) | Research Engine Modularization & Bug Fixes | Refactored into `configs/`, `data_pipeline/`, `models/`, `training/`, `xai_engine/`, `eci_metrics/`, `evaluation/`, `demo_app/`, `tests/`. Fixed `top_k_binary_mask` sparse collapse + added status sentinels (`eci_metrics/calculator.py`), regex zero-leakage splitting (`data_pipeline/splitter.py`), continuous differentiable `AttentionGatedShortcutLoss` (`models/regularized_loss.py`), trained baseline & mitigated checkpoints (`outputs/checkpoints/*.pt`), comparative evaluation (`N=60`), IEEE paper (`paper/main.tex`). | `outputs/reports/model_comparison_metrics.json`, `data/split_manifest.json`, `tests/test_smoke.py`, `tests/test_pipeline_integration.py` | **VERIFIED:** `15/15` research tests pass on MPS; comparative `N=60` metrics persisted (`Baseline AUROC 1.0`, `Mitigated AUROC 0.9967`, `IoU +12.71%`). |
| **Stage 3** (`2026-12-09 00:54`, commit `8b4454c`) | ECI TrustOps Phase 0 Baseline Checkpoint | Created branch `feature/eci-trustops-platform`. Committed clean research modules, verified `weights_only=True` & SHA-256 on all 4 `.pt` checkpoints, measured real MPS single-image fast pipeline (`13.59s`), documented `lungmask` NumPy uint8 fallback and `0.45` vs `0.60` threshold discrepancy. | `docs/engineering/ENVIRONMENT_REPORT.md`, `PHASE_00_REPORT.md` | **VERIFIED (GATE 0 PASSED)** |
| **Stage 4** (`2026-12-09 01:20`, commit `a14b3f0`) | Full-Stack ECI TrustOps Platform Build | Added `platform_shared/`, `apps/api/`, `apps/worker/`, `apps/web/`, `migrations/`, `infrastructure/`, `scripts/`, `tests/platform/`, `docs/architecture/`, `docs/engineering/`. Provisioned PostgreSQL `eci_trustops` + `eci_trustops_test`, Redis, Next.js build (`15/15` routes), upgraded `redis>=6.1` for Celery `5.7`, fixed ESLint `.next` ignores, passed Playwright E2E + Locust 10u/25u benchmarks. | Commits `a14b3f0`, `3049042`; `docs/engineering/VERIFICATION_LEDGER.md` | **VERIFIED:** Research `15/15` + Platform `11/11` + Vitest `2/2` + Ruff + ESLint + Typecheck + Playwright E2E (`scanId=c043899e...`) passed after final commit `3049042`. |

## Key Discrepancies Across History (Do Not Confuse)
1. **`src/` (Legacy) vs. Modular Engine (`eci_metrics/`, `configs/`, etc.):** Legacy `src/` remains in repo for archival reference only; **modular packages (`configs/`, `data_pipeline/`, `models/`, `xai_engine/`, `eci_metrics/`) are the authoritative research source of truth** used by `run_pipeline.py`, `demo_app/app.py`, and `apps/worker/research_adapter.py`.
2. **Dataset Test Split Counts:** `README.md` (`b3d6564`) refers to an earlier dataset layout (`AUROC 0.9891`); `data/split_manifest.json` partitions `5,856` images (`2,790` patients) into `train=4,157`, `val=860`, `test=839` (`0%` patient leakage); `model_comparison_metrics.json` evaluates a stratified balanced `N=60` subset (`30 NORMAL`, `30 PNEUMONIA`) from `test`. Historical references to `N=879` in external notes could not be matched to `split_manifest.json` (`test=839`) and are marked **UNRESOLVED HISTORICAL DIFFERENCE**.

---

<a id="section-04"></a>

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

---

<a id="section-05"></a>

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

---

<a id="section-06"></a>

# 05 — Low-Level Design (LLD) & Execution Traces

## 1. Key Service Interfaces & Patterns
- **Dependency Injection (FastAPI `Depends`):** `get_db()` yields request-scoped SQLAlchemy `Session`; `get_current_auth()` resolves `AuthContext(session_id, user, organization, role, csrf_secret)`; `verify_csrf()` validates `X-CSRF-Token` via `hmac.compare_digest`; `require_roles(...)` / `require_roles_with_csrf(...)` enforce RBAC before route handlers execute. `[SOURCE: apps/api/app/auth/router.py:72-145]`
- **Error Handling Pattern:** Services raise `DomainError(status_code, error_code, detail, headers)` caught globally by `domain_error_handler`, attaching `request_id_var.get()` so every error returns `{detail, error_code, request_id}` without leaking tracebacks. `[SOURCE: apps/api/app/core/errors.py:12-34]`
- **Class Design Diagram (`platform_shared` + `apps/worker`):**
```mermaid
classDiagram
    class ResearchEngineAdapter {
        -_lock: Lock
        -_loaded_key: tuple
        -_loaded_model: Module
        +load_model(relpath, sha256) Module
        +preprocess(image_bytes) tuple
        +predict(model, tensor) tuple
        +generate_lung_mask(img_clahe) tuple
        +explain(model, tensor, display_rgb, fast_mode) dict
        +calculate_eci(explanations, lung_mask) dict
    }
    class LocalPrivateStorage {
        +root: Path
        +resolve_safe_path(storage_key) Path
        +validate_and_store_upload(data, filename, org_id, max_bytes, max_pixels) StoredImageInfo
        +store_artifact_bytes(org_id, analysis_id, name, data) tuple
        +read_bytes(storage_key) bytes
    }
    class CircuitBreaker {
        +failure_threshold: int = 3
        +recovery_seconds: int = 60
        +allow_request() bool
        +record_success()
        +record_failure()
    }
    ResearchEngineAdapter --> GradCAM
    ResearchEngineAdapter --> LocalPrivateStorage : bytes read/write via worker
```

## 2. Source-Level Trace of All 25 Core Workflows
1. **Application Startup:** `apps/api/app/main.py:create_app()` loads `Settings`, attaches CORS + `request_context_and_security_headers` middleware + exception handlers, registers 7 routers, and starts `_outbox_relay_loop` in `lifespan()`. Worker boots via `apps/worker/celery_app.py` and fires `@worker_ready.connect` -> `start_worker_heartbeat_daemon()` (`apps/worker/tasks.py:42-67, 646-648`).
2. **User Login (`POST /api/v1/auth/login`):** `login()` normalizes phone (`normalize_phone`), checks Redis rate limit (`login:{ip}:{phone}`, max 5/60s), verifies `user.is_active` and Argon2id hash (`verify_password`), resolves active `Membership` + `Organization`. `[SOURCE: apps/api/app/auth/router.py:201-249]`
3. **Session Creation (`_issue_session`):** Generates 32-byte `raw_token` + 24-byte `csrf_secret`, inserts `AuthSession(token_hash=sha256(raw_token))`, audits `AUTH_LOGIN_SUCCESS`, sets `HttpOnly`, `SameSite=Lax` cookie `eci_session`. `[SOURCE: apps/api/app/auth/router.py:148-198]`
4. **Authenticated Request:** Cookie `eci_session` hashed with SHA-256 -> lookup non-revoked, unexpired `AuthSession` joined with active `User`, `Organization`, `Membership`. `[SOURCE: apps/api/app/auth/router.py:86-119]`
5. **Authorization Check:** `require_roles` / `verify_csrf` verifies role tuple and CSRF double-submit header; domain queries additionally filter `Model.organization_id == auth.organization.id`.
6. **Scan Upload (`POST /api/v1/scans`):** Checks disk headroom (`>= 8.0 GiB`), reads `max_upload_bytes + 1`, checks `Idempotency-Key` (`409 IDEMPOTENCY_CONFLICT` on fingerprint mismatch), checks `MAX_ACTIVE_JOBS_PER_ORG` (`25`, `429`), checks org quota (`storage_quota_bytes`). `[SOURCE: apps/api/app/scans/router.py:52-130]`
7. **Image Validation (`validate_and_store_upload`):** Rejects empty/oversized, checks JPEG `\xff\xd8\xff` or PNG `\x89PNG\r\n\x1a\n` magic bytes, enforces `Image.MAX_IMAGE_PIXELS = 25_000_000`, calls `img.verify()` and full RGB decode. `[SOURCE: platform_shared/storage.py:72-141]`
8. **Artifact Storage:** Canonical path `org_{org_id}/scans/{uuid}{ext}` verified via `Path.resolve().is_relative_to(self.root)`, written atomically via `tempfile.mkstemp` + `fsync` + `os.replace`. `[SOURCE: platform_shared/storage.py:57-70, 145-149]`
9. **Database Transaction & 10. Outbox Creation:** Single DB commit writes `Scan`, `ProcessingJob`, `JobEvent(seq=1)`, `OutboxEvent(JOB_ENQUEUE_REQUESTED)`, `AuditEvent(SCAN_CREATED)`, and `IdempotencyKey` (`apps/api/app/scans/router.py:157-237`).
11. **Redis Queue Publication:** `dispatch_pending_outbox()` selects unpublished `OutboxEvent` rows `FOR UPDATE SKIP LOCKED`, dispatches `sender.send_task("eci_worker.process_scan_job", queue="eci_inference")`, marks `published_at` or increments `attempts` + exponential backoff (`min(60, 2**attempts)`). `[SOURCE: apps/api/app/jobs/outbox.py:34-70]`
12. **Worker Consumption:** `_execute_job_pipeline()` acquires `ProcessingJob` row `FOR UPDATE`, skips if `COMPLETED`/`CANCELLED` or active lease, sets `PROCESSING`, increments `attempt_count`, sets `lease_expires_at = now + 180s`, checks org-isolated `cache_key` in `AnalysisResult`. `[SOURCE: apps/worker/tasks.py:165-275]`
13. **Model Loading (`load_model`):** Verifies checkpoint path under `outputs/checkpoints/`, validates SHA-256 matches `model_ver.checkpoint_sha256`, clears prior MPS model if switching, calls `torch.load(..., map_location=DEVICE, weights_only=True)`. `[SOURCE: apps/worker/research_adapter.py:42-67]`
14. **Image Preprocessing (`preprocess`):** Decodes RGB -> `apply_clahe()` -> Albumentations `Resize(380,380)+Normalize+ToTensorV2` -> `denormalize()`. `[SOURCE: apps/worker/research_adapter.py:69-74]`
15. **Inference (`predict`):** `model.eval()` + `torch.no_grad()` + `torch.sigmoid(logit)`. `[SOURCE: apps/worker/research_adapter.py:76-82]`
16. **Lung Segmentation (`generate_lung_mask`):** Captures `RuntimeWarning` to detect `LMInferer fallback engaged` vs `r231`, encodes `(380,380)` grayscale PNG. `[SOURCE: apps/worker/research_adapter.py:84-96]`
17. **XAI Generation (`explain`):** Runs `GradCAM`, `compute_ig` (15 or 30 steps), `compute_shap` (4 or 8 bg samples), `compute_lime` (50 or 80 samples); blends each JET overlay PNG at `alpha=0.45`. `[SOURCE: apps/worker/research_adapter.py:107-212]`
18. **ECI Computation (`calculate_eci`):** Passes succeeded heatmaps + `lung_mask` into untouched `compute_eci_v2()`. `[SOURCE: apps/worker/research_adapter.py:214-224]`
19. **Policy Evaluation (`evaluate_policy`):** Evaluates pinned `PolicyVersion` thresholds -> returns `REVIEW_REQUIRED`, `NO_ADDITIONAL_FLAG`, `INSUFFICIENT_EVIDENCE`, or `ANALYSIS_INVALID`. `[SOURCE: platform_shared/policies.py:37-194]`
20. **Result Persistence:** Stores PNG artifacts privately, writes `AnalysisResult`, `XaiArtifact` rows, `LlmRun`, sets `scan.review_status = 'PENDING_REVIEW'` if `policy_decision.review_required`, marks job `COMPLETED`. `[SOURCE: apps/worker/tasks.py:412-525]`
21. **SSE Publication & 22. Browser Progress Update:** `_emit_job_event()` commits `JobEvent(seq)` to Postgres and `rclient.publish("job_events:{job_id}")`. FastAPI `stream_job_events()` reads missed `seq > last_sent_seq` rows + listens to Redis PubSub; Next.js `EventSource(..., {withCredentials: true})` updates progress bar and stages live. `[SOURCE: apps/api/app/jobs/router.py:203-318]`
23. **Human Review (`POST /api/v1/scans/{id}/reviews`):** Reviewer-only RBAC, locks `Scan` `FOR UPDATE`, checks `scan.review_version == payload.expected_version` (`409` on mismatch), preserves original prediction untouched, writes `ReviewRecord`, increments `review_version`. `[SOURCE: apps/api/app/reviews/router.py:118-174]`
24. **Audit Record Creation:** `record_audit_event()` writes sanitized details + `correlation_id` in same transaction as business mutations.
25. **Logout (`POST /api/v1/auth/logout`):** Validates CSRF, sets `AuthSession.revoked_at = now()`, audits `AUTH_LOGOUT`, deletes `eci_session` cookie.

---

<a id="section-07"></a>

# 06 — Database Engineering & Complete PostgreSQL Schema

Authoritative Source: `platform_shared/models.py` & `migrations/versions/c6484d91dbfd_initial_schema.py` (`17` tables). All timestamps use `TIMESTAMP WITH TIME ZONE` (`UTC`).

## 1. Entity Relationship Diagram (ERD)
```mermaid
erDiagram
    organizations ||--o{ memberships : "has (CASCADE)"
    users ||--o{ memberships : "holds (CASCADE)"
    users ||--o{ auth_sessions : "owns (CASCADE)"
    organizations ||--o{ auth_sessions : "scopes (CASCADE)"
    organizations ||--o{ scans : "isolates (CASCADE)"
    users ||--o{ scans : "uploads (RESTRICT)"
    scans ||--o{ processing_jobs : "executes (CASCADE)"
    users ||--o{ processing_jobs : "triggers (RESTRICT)"
    model_versions ||--o{ processing_jobs : "pinned (RESTRICT)"
    policy_versions ||--o{ processing_jobs : "pinned (RESTRICT)"
    processing_jobs ||--o{ job_events : "emits (CASCADE)"
    processing_jobs ||--o| analysis_results : "produces (uq_analysis_job)"
    scans ||--o{ analysis_results : "has (CASCADE)"
    analysis_results ||--o{ xai_artifacts : "stores (CASCADE)"
    analysis_results ||--o{ llm_runs : "narrates (CASCADE)"
    scans ||--o{ review_records : "reviewed_in (CASCADE)"
    analysis_results ||--o{ review_records : "evidenced_by (RESTRICT)"
    users ||--o{ review_records : "reviewed_by (RESTRICT)"
    organizations ||--o{ audit_events : "audits (SET NULL)"
```

## 2. Complete Table & Constraint Data Dictionary
1. **`organizations`**: `id` (UUID PK), `slug` (VARCHAR(64) UNIQUE), `name` (VARCHAR(160)), `is_active` (BOOL), `storage_quota_bytes` (BIGINT, default 512 MiB), `created_at` (TZ).
2. **`users`**: `id` (UUID PK), `phone_e164` (VARCHAR(24) UNIQUE indexed), `email` (VARCHAR(255) UNIQUE nullable), `full_name` (VARCHAR(160)), `password_hash` (TEXT Argon2id), `is_active` (BOOL), `phone_verified` (BOOL), `created_at`, `updated_at`.
3. **`memberships`**: `id` (UUID PK), `user_id` (FK `users.id` CASCADE), `organization_id` (FK `organizations.id` CASCADE), `role` (VARCHAR(32), CHECK `role IN ('operator','reviewer','admin')`), `is_active`, `created_at`, UNIQUE `(user_id, organization_id)`.
4. **`auth_sessions`**: `id` (UUID PK), `user_id` (FK CASCADE), `organization_id` (FK CASCADE), `token_hash` (VARCHAR(64) UNIQUE), `csrf_secret` (VARCHAR(64)), `ip_address`, `user_agent`, `expires_at`, `revoked_at` (nullable), `created_at`. Indexes on `token_hash` and `(user_id, organization_id)`.
5. **`otp_challenges`**: `id` (UUID PK), `phone_e164` (indexed), `provider_name`, `code_hash` (SHA-256), `attempt_count` (CHECK `>= 0`), `max_attempts` (5), `expires_at`, `consumed_at`, `created_at`.
6. **`model_versions`**: `id` (UUID PK), `name`, `version_tag` (UNIQUE pair `uq_model_name_version`), `architecture`, `checkpoint_relpath`, `checkpoint_sha256`, `preprocessing_version`, `class_mapping` (JSONB), `training_provenance` (JSONB), `evaluation_provenance` (JSONB), `validation_status` (CHECK `UNVALIDATED|VALIDATED|FAILED_VALIDATION`), `is_active` (BOOL), `activated_at`, `created_at`.
7. **`policy_versions`**: `id` (UUID PK), `policy_key`, `version_tag` (UNIQUE pair), `eci_version`, `eci_low_threshold`, `eci_high_threshold`, `corner_penalty_threshold`, `lung_overlap_min_threshold`, `require_all_four_methods`, `threshold_basis`, `notes` (TEXT), `is_active`, `created_at`.
8. **`scans`**: `id` (UUID PK), `organization_id` (FK CASCADE), `uploaded_by_user_id` (FK RESTRICT), `storage_key` (UNIQUE), `original_filename_sanitized`, `mime_type`, `file_size_bytes` (BIGINT), `width`, `height`, `image_sha256`, `review_status` (CHECK `NOT_REQUESTED|PENDING_REVIEW|IN_REVIEW|REVIEWED|REOPENED`), `review_version` (INT optimistic lock), `created_at`. Indexes: `(organization_id, created_at)`, `(organization_id, image_sha256)`.
9. **`processing_jobs`**: `id` (UUID PK), `organization_id` (FK), `scan_id` (FK), `created_by_user_id` (FK RESTRICT), `model_version_id` (FK RESTRICT), `policy_version_id` (FK RESTRICT), `status` (CHECK `QUEUED|PROCESSING|RETRY_WAIT|COMPLETED|FAILED|CANCELLED`), `current_stage`, `stages_completed`, `stages_total`, `fast_mode`, `xai_config_hash`, `cache_key` (indexed), `cache_hit`, `correlation_id`, `attempt_count` (`>=0`), `max_attempts` (`>=1`), `worker_id`, `lease_expires_at`, `failure_code`, `failure_detail`, `started_at`, `completed_at`, `created_at`. Indexes: `(organization_id, status)`, `(status, lease_expires_at)`.
10. **`job_events`**: `id` (BIGINT autoincrement PK), `job_id` (FK CASCADE), `organization_id` (UUID), `seq` (INT), `event_type`, `stage`, `status`, `payload` (JSONB), `created_at`. Index `(job_id, seq)`.
11. **`analysis_results`**: `id` (UUID PK), `organization_id` (FK), `scan_id` (FK), `job_id` (FK UNIQUE `uq_analysis_job`), `model_version_id` (FK), `policy_version_id` (FK), `cache_key`, `is_valid_for_cache`, `predicted_label`, `model_probability`, `device_used`, `lung_mask_source`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, `agreement`, `eci_breakdown` (JSONB), `method_runtime_ms` (JSONB), `policy_status`, `triggered_rules` (JSONB), `policy_explanation`, `total_runtime_ms`, `created_at`. Index `(cache_key, organization_id)`.
12. **`xai_artifacts`**: `id` (UUID PK), `organization_id`, `analysis_result_id` (FK CASCADE), `artifact_type`, `method_name`, `status`, `storage_key` (UNIQUE), `mime_type`, `sha256`, `runtime_ms`, `error_message`, `created_at`. Index `analysis_result_id`.
13. **`review_records`**: `id` (UUID PK), `organization_id`, `scan_id`, `analysis_result_id` (FK RESTRICT), `reviewer_user_id` (FK RESTRICT), `decision` (CHECK `AGREE_WITH_MODEL_OUTPUT|DISAGREE_WITH_MODEL_OUTPUT|EXPLANATION_UNRELIABLE|REANALYSIS_REQUESTED`), `explanation_quality`, `notes`, `review_version_snapshot`, `created_at`. Index `(organization_id, scan_id)`.
14. **`audit_events`**: `id` (BIGINT PK), `organization_id` (FK SET NULL), `actor_user_id` (FK SET NULL), `action` (indexed), `resource_type`, `resource_id`, `outcome`, `correlation_id`, `ip_address`, `details` (JSONB), `created_at`. Index `(organization_id, created_at)`.
15. **`outbox_events`**: `id` (UUID PK), `aggregate_type`, `aggregate_id`, `event_type`, `payload` (JSONB), `attempts`, `last_error`, `next_retry_at`, `published_at`, `created_at`. Index `(published_at, next_retry_at)`.
16. **`idempotency_keys`**: `id` (UUID PK), `organization_id`, `user_id`, `operation`, `key`, `request_fingerprint`, `response_status`, `response_body` (JSONB), `created_at`. UNIQUE `(organization_id, user_id, operation, key)`.
17. **`llm_runs`**: `id` (UUID PK), `organization_id`, `analysis_result_id` (FK CASCADE), `provider`, `model_name`, `status`, `fallback_used`, `summary_payload` (JSONB), `latency_ms`, `error_code`, `created_at`.

## 3. DB Constraints vs Application Enforcement & Schema Limitations
- **DB-enforced:** Role enum, Job status enum, Review status/decision enums, `uq_analysis_job` (prevents duplicate analysis rows on retry), `uq_idemp_scope`, `uq_membership_user_org`, FK cascades/restricts.
- **Application-enforced:** Tenant filtering (`organization_id`), CSRF verification, admin-vs-reviewer separation of duties, and optimistic version check (`scan.review_version == expected_version` inside `FOR UPDATE`).
- **Schema Limitations:** `outbox_events` and `idempotency_keys` grow monotonically without a scheduled retention purge job yet; PostgreSQL row-level security (RLS) is not enabled natively (enforced at SQLAlchemy repository/router layer instead).

---

<a id="section-08"></a>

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

---

<a id="section-09"></a>

# 08 — Frontend Architecture & User Experience

Built with **Next.js 15.5 (`App Router`) + React 19 + TypeScript (strict) + Tailwind CSS v4 + Zod + Lucide Icons**. Legacy Streamlit app (`demo_app/app.py`) is kept isolated as a standalone research demo.

## 1. Core Frontend Mechanics
- **Typed API Client (`apps/web/src/lib/api.ts`):** Uses `credentials: "include"` for `HttpOnly` cookie sessions (`eci_session`). Stores `csrf_token` strictly in module-scoped memory (`cachedCsrfToken`) — zero `localStorage` tokens, zero `NEXT_PUBLIC_*` secrets. Automatically attaches `X-CSRF-Token` on `POST|PUT|PATCH|DELETE`.
- **Auth Context (`apps/web/src/components/AuthProvider.tsx`):** Fetches `GET /api/v1/auth/me` on mount, hydrates `csrf_token`, redirects unauthenticated users away from protected routes to `/login`.
- **Shell & Role Navigation (`apps/web/src/components/AppShell.tsx`):** Filters sidebar links strictly by `session.role` (`operator`, `reviewer`, `admin`); provides sign-out button calling `POST /api/v1/auth/logout`.
- **Design System (`apps/web/src/components/ui.tsx`):** Neutral slate enterprise theme, semantic `StatusBadge`, `Card`, `ResearchNoticeBanner`, zero emojis, zero Google Font network fetches (uses system UI font stack).

## 2. Complete Page Inventory (`13` Application Routes)

| Route | Allowed Roles | Backend Calls | Implemented UI Behavior & Functional Status | Source File |
|---|---|---|---|---|
| `/` | Public | `/api/v1/auth/me` | Redirects to `/dashboard` or `/login`. | `apps/web/src/app/page.tsx` |
| `/login` | Public | `POST /auth/login`, `GET /auth/me` | Zod phone/password validation, optional org slug, role-based post-login redirect (`/reviews` for reviewer, `/admin/system` for admin, `/dashboard` for operator). **VERIFIED** | `apps/web/src/app/login/page.tsx` |
| `/dashboard` | All auth | `GET /scans`, `GET /jobs` | Live tenant scan counts, active/failed job counters, flagged count, recent scans & jobs tables with empty states. **VERIFIED** | `apps/web/src/app/dashboard/page.tsx` |
| `/scans` | All auth | `GET /scans` | Paginated scans list with `review_status` filter dropdown and links to `/scans/[id]`. **VERIFIED** | `apps/web/src/app/scans/page.tsx` |
| `/scans/new` | All auth | `POST /scans`, `GET /jobs/{id}`, `EventSource /jobs/{id}/events` | File picker, Fast vs Full XAI mode checkbox, UUID `Idempotency-Key`, live SSE stage progress bar & event log (`Last-Event-ID` / terminal `STREAM_END`). **VERIFIED** | `apps/web/src/app/scans/new/page.tsx` |
| `/scans/[id]` | All auth | `GET /scans/{id}`, `GET /scans/{id}/analysis`, `GET /artifacts/{id}` | Prediction card, ECI v2 card, Corner Penalty + `lung_mask_source`, side-by-side original radiograph vs overlay with interactive opacity slider (`15–100%`) and 5 artifact selector tabs (`lung_mask`, `gradcam`, `ig`, `shap`, `lime`), deterministic policy rules, LLM/fallback evidence summary, provenance & pairwise IoU table. **VERIFIED** | `apps/web/src/app/scans/[id]/page.tsx` |
| `/jobs` | All auth | `GET /jobs`, `POST /jobs/{id}/retry`, `POST /jobs/{id}/cancel` | Auto-polls every 4s, shows stage progress & cache hit indicator, functional Retry (on `FAILED`) and Cancel (on `QUEUED`/`RETRY_WAIT`). **VERIFIED** | `apps/web/src/app/jobs/page.tsx` |
| `/reviews` | `reviewer`, `admin` | `GET /reviews` | Policy-prioritized queue with `review_status` filter. **VERIFIED** | `apps/web/src/app/reviews/page.tsx` |
| `/reviews/[id]` | `reviewer`, `admin` (`reviewer` submits) | `GET /scans/{id}`, `GET /analysis`, `GET /reviews/{id}`, `POST /scans/{id}/reviews` | Displays all valid artifacts, policy text, optimistic-lock `expected_version` form (disabled with explanation for non-reviewers), and persisted review history. **VERIFIED** | `apps/web/src/app/reviews/[id]/page.tsx` |
| `/models` | All auth (`admin` activates) | `GET /models`, `POST /models/{id}/activate` | Lists checkpoints, SHA-256 hashes, `N=60` eval metrics, policy threshold specs; Admin sees `Verify & Activate` confirmation button. **VERIFIED** | `apps/web/src/app/models/page.tsx` |
| `/admin/users` | `admin` | `GET /admin/users`, `PATCH /admin/users/{id}/role` | Org user list + live role dropdown (self-demotion disabled). **VERIFIED** | `apps/web/src/app/admin/users/page.tsx` |
| `/admin/audit` | `admin` | `GET /admin/audit` | Append-only audit events table with timestamps, action, resource, outcome, correlation ID. **VERIFIED** | `apps/web/src/app/admin/audit/page.tsx` |
| `/admin/system` | `admin` | `GET /admin/metrics` | Auto-polls 5s: Worker heartbeat badge, Redis status, queue depth, outbox pending, cache hit rate, measured p50/p95 runtime, job status distribution, LLM fallback stats. **VERIFIED** | `apps/web/src/app/admin/system/page.tsx` |
| `/settings` | All auth | `AuthProvider` | Session identity, normalized phone, org tenant, role, revoke logout button. **IMPLEMENTED** | `apps/web/src/app/settings/page.tsx` |

## 3. UI Caveats & Limitations
- Note that `apps/web/package.json` implements native `fetch` + `React` hooks + `EventSource` directly (TanStack Query was intentionally omitted to reduce bundle bloat and stay strictly within SSD constraints).
- `/scans/new` uploads one file per submission (`Idempotency-Key` generated client-side); multi-file drag-and-drop queue batching is not implemented.
- Client route hiding in `AppShell` is convenience UX only; real security is enforced server-side (`403`/`404`).

---

<a id="section-10"></a>

# 09 — Authentication, Authorization, Multi-Tenancy & Security Controls

## 1. Implemented Authentication Architecture (Opaque Sessions, NOT JWT)
1. **Phone Normalization:** `normalize_phone()` (`platform_shared/security.py:29-42`) parses inputs via Google `phonenumbers` library (`default_region="IN"`) into strict E.164 (`+919000000101`).
2. **Password Hashing:** `Argon2id` via `argon2-cffi` (`time_cost=2, memory_cost=65536, parallelism=2, hash_len=32, salt_len=16`). Plaintext passwords are never stored, logged, or returned.
3. **Opaque Server-Side Sessions:** `_issue_session()` generates a 32-byte URL-safe random token (`secrets.token_urlsafe(32)`), stores **only its SHA-256 digest** (`token_hash`) in `auth_sessions`, and sets cookie `eci_session` with `HttpOnly=True`, `SameSite="lax"`, `Path="/"`, `Secure=settings.cookie_secure` (`false` for HTTP `localhost`, `true` in HTTPS production).
4. **CSRF Protection:** Each session binds a 24-byte `csrf_secret` returned in `/auth/login` and `/auth/me` JSON responses and validated in constant time (`hmac.compare_digest`) via `X-CSRF-Token` header on all `POST|PUT|PATCH|DELETE` mutations (`verify_csrf`).
5. **Rate Limiting:** Redis-backed window counter (`5` attempts per `60s` per `IP + E.164 phone`) returning HTTP `429` + `Retry-After` header, with automatic thread-safe in-memory fallback if Redis is down (`apps/api/app/core/rate_limit.py`).
6. **OTP Architecture:** `OtpProvider` protocol (`apps/api/app/auth/router.py:34-55`) defines `DevelopmentOtpProvider` (disabled unless `DEV_OTP_ENABLED=true` AND `APP_ENV=development`) and `DisabledWhatsAppOtpProvider` (raises `RuntimeError`). Real SMS/WhatsApp OTP delivery is **NOT** verified/active; phone ownership is marked `phone_verified=False` on seeded demo accounts.

## 2. RBAC & Separation of Duties Matrix
Enforced strictly in FastAPI `Depends(...)` guards (`apps/api/app/auth/router.py:122-145`):

| Permission / Endpoint | `operator` | `reviewer` | `admin` | Enforcement Source |
|---|---|---|---|---|
| Upload scans (`POST /scans`) | YES | YES | YES | `scans/router.py:57` |
| List own/org jobs (`GET /jobs`) | Own only | Org all | Org all | `jobs/router.py:55` |
| Inspect org scans & XAI (`GET /scans*`, `/artifacts*`) | YES (own org) | YES (own org) | YES (own org) | `scans/router.py:243-485` |
| Cancel / Retry jobs | YES | Retry only | YES | `jobs/router.py:95,147` |
| View Review Queue (`GET /reviews*`) | **403 Denied** | YES | YES | `reviews/router.py:36,91` |
| Submit Research Review (`POST /scans/{id}/reviews`) | **403 Denied** | **YES** | **403 Denied** | `reviews/router.py:122` |
| View Models & Policies (`GET /models`) | YES | YES | YES | `model_registry/router.py:32` |
| Activate Model (`POST /models/{id}/activate`) | **403 Denied** | **403 Denied** | **YES** | `model_registry/router.py:76` |
| Manage Users / Read Audit / Metrics (`GET /admin/*`) | **403 Denied** | **403 Denied** | **YES** | `admin/router.py:41,71,106,138` |

## 3. Multi-Tenant Isolation & Upload Security
- **Tenant Isolation:** `AuthContext.organization` is resolved from `auth_sessions.organization_id` (server-side DB lookup), never trusting client headers or URL params. Cross-tenant IDs return `404` (`SCAN_NOT_FOUND` / `JOB_NOT_FOUND` / `ARTIFACT_NOT_FOUND`), leaking zero existence signals (`tests/platform/security/test_auth_rbac_upload.py:155-161`).
- **Upload Validation (`platform_shared/storage.py:72-169`):**
  1. Reads bounded `max_upload_bytes + 1` (`15 MB` cap -> HTTP `413`).
  2. Checks raw header magic bytes (`\xff\xd8\xff` JPEG, `\x89PNG\r\n\x1a\n` PNG -> HTTP `415`).
  3. Sets `Image.MAX_IMAGE_PIXELS = 25_000_000` (decompression-bomb protection -> `413`), runs `Image.open().verify()` + full `.convert("RGB").load()` decode (`400` on corrupt images).
  4. Discards user filename for filesystem writes (`org_{org_id}/scans/{uuid}{ext}`), enforces `Path.resolve().is_relative_to(root)`, writes via `mkstemp` + `fsync` + `os.replace`.
  5. Artifacts served exclusively via `GET /api/v1/artifacts/{ref}` with `X-Content-Type-Options: nosniff`, never mounted as static files.

## 4. Security Testing Evidence & Unresolved Deployment Risks
- **Verified Tests:** `test_unauthenticated_and_invalid_login_rejected`, `test_rbac_upload_csrf_idempotency_and_cross_tenant_isolation`, `test_cache_key_isolation_and_security_helpers`, and Locust `429` login throttling check (`7/10` throttled).
- **Remaining Risks / Deployment Restrictions:** Local HTTP requires `COOKIE_SECURE=false`; `npm audit` could not query online advisory DB inside offline sandbox; PostgreSQL RLS is app-enforced rather than DB policy-enforced; **no formal HIPAA/GDPR/SOC2 certification or external penetration test performed.**

---

<a id="section-11"></a>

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

---

<a id="section-12"></a>

# 11 — Complete AI/ML Research Engine

Authoritative Research Source: `configs/base_config.py`, `data_pipeline/`, `models/`, `training/`, `evaluation/`, `outputs/reports/`.

## 1. Dataset & Zero-Leakage Patient Stratification
- **Dataset:** Kermany Pediatric Chest X-ray Cohort (`Guangzhou Women and Children's Medical Center`, pediatric ages 1–5; public Kaggle research archive under `data/raw/chest_xray/`). `[SOURCE: paper/main.tex:135-138]`
- **Regex Patient Extraction (`data_pipeline/splitter.py:18-62`):**
  - Pneumonia: `^person(\d+)_(virus|bacteria)_(\d+)` -> patient ID `pneu_{id}`
  - Normal: `^(?:NORMAL2-IM|IM)-(\d+)-` -> patient ID `norm_{id}`
- **Authoritative Split Manifest (`data/split_manifest.json`, `seed=42`, verified `patient_disjointness_verified=true`):**
  - **Total:** `5,856` images across `2,790` unique patients (`0.00%` overlap across splits).
  - **Train (70%):** `4,157` images, `1,953` patients (`3,045` Pneumonia, `1,112` Normal).
  - **Validation (15%):** `860` images, `418` patients (`618` Pneumonia, `242` Normal).
  - **Test (15%):** `839` images, `419` patients (`610` Pneumonia, `229` Normal).
  - *Reconciliation Note:* Legacy `README.md` (`b3d6564`) and some early drafts cited different split metrics/counts (`N=879` in external notes); `data/split_manifest.json` (`839` test images) is the verified cohort source of truth.

## 2. Preprocessing & Lung Segmentation
- **CLAHE (`data_pipeline/preprocessing.py:23-42`):** OpenCV `createCLAHE(clipLimit=2.0, tileGridSize=(8,8))` applied per RGB channel.
- **Transforms (`get_val_transforms`, `get_train_transforms`):** Resize `(380, 380)`, ImageNet mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`. Training adds horizontal flip (`p=0.5`), rotation (`±10 deg`, `p=0.5`), brightness/contrast (`0.15`, `p=0.4`) — **no vertical flip**.
- **Lung Segmentation (`get_lung_mask`, lines 45–80):** Calls `lungmask.LMInferer(modelname="R231", fillmodel="LTRCLobes", force_cpu=True)`. **CRITICAL KNOWN ISSUE:** Under installed `numpy==2.2.6` and `lungmask==0.2.20`, `LMInferer.apply` throws `Python integer 600 out of bounds for uint8` and engages the **geometric ellipse fallback** (`cv2.ellipse` centered `(w//2, 0.50h)`, axes `(0.40w, 0.38h)`, ~`47.88%` area coverage). `ResearchEngineAdapter.generate_lung_mask` captures this `RuntimeWarning` and surfaces `lung_mask_source="ellipse_fallback"` vs `"r231"` transparently!

## 3. Backbone, Checkpoints & Training Schedules
- **Architecture (`models/backbones.py:11-50`):** `EfficientNet.from_pretrained("efficientnet-b4")` (`17.6M` total params), head replaced with `Dropout(0.4) -> Linear(1792, 1)` + sigmoid output (`NORMAL < 0.5 <= PNEUMONIA`). Target layer for Grad-CAM & attention hook: `model._blocks[-1]._project_conv` (`12x12` spatial resolution).
- **Verified Checkpoints (`outputs/checkpoints/`, all `weights_only=True`, `706` state keys):**
  - `baseline_efficientnet_b4.pt` (`67.65 MB`, sha256 `6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508`, identical to `best_model.pt`).
  - `best_head.pt` (`67.65 MB`, sha256 `9349c39ccd705da7ca6cd6f7a1e901dddf38d1df6465efe4bb44e4b6252fca52`).
  - `mitigated_efficientnet_b4.pt` (`67.66 MB`, sha256 `18e188a07f1091b936674c5af8a1aae1adf8a7045b17a000c75f0ea03e9d6afc`).
- **Baseline Training (`training/trainer.py`, `outputs/reports/baseline_training_history.json`):** `WeightedRandomSampler`, `SmoothBCELoss(smoothing=0.1)`. Phase 1 (5 epochs frozen head): Val AUROC rose `0.9140 -> 0.9711`. Phase 2 (10 epochs unfreezing last 5 blocks + `_bn1`): Val AUROC reached **`0.9923`** (acc `95.47%`, F1 `0.9677` on `N=860` val).
- **Mitigated Training (`training/mitigated_trainer.py`, `models/regularized_loss.py`):** Initialized from `best_head.pt`, unfreezes last 5 blocks + `_bn1`, trained **`3` epochs** using `AttentionGatedShortcutLoss(lambda_corner=0.50, lambda_lung=0.25, temperature=1.0, smoothing=0.10)`. Training `corner_loss` dropped `0.0257 -> 0.0215`, `out_of_lung_loss` dropped `0.4373 -> 0.4249`, Val AUROC reached **`0.9860`** (acc `94.19%`, F1 `0.9583` on `N=860` val). Backpropagation gradient flow `features.grad.norm() > 0` is verified in `tests/test_pipeline_integration.py:test_02_attention_gated_loss_backward`.

## 4. Held-Out Comparative Evaluation (`N=60` Balanced Subset)
Source: `outputs/reports/model_comparison_metrics.json` (generated by `evaluation/compare_models.py` with `eval_limit=60`, `seed=42`, `fast_xai=True`, `30 NORMAL / 30 PNEUMONIA` from test cohort):

| Metric | Baseline (`v1.0`) | Mitigated (`v2.0`) | Wilcoxon Paired p-value | Honest Interpretation |
|---|---:|---:|---|---|
| **AUROC / PR-AUC** | `1.0000` / `1.0000` | `0.9967` / `0.9970` | — | Strong discrimination preserved on `N=60` subset |
| **Accuracy / F1** | `100.0%` / `1.0000` | `96.67%` / `0.9655` | — | Sensitivity `93.33%`, Specificity `100.0%` |
| **Mean Pairwise IoU** | `0.2749` | **`0.3098` (+12.71%)** | — | Inter-method consensus improved |
| **Mean Lung Overlap (LO)** | `0.3917` | `0.3529` (-9.90%) | `p = 2.31e-03` (`W=501`) | Dropped slightly; confounded by ellipse fallback mask |
| **Mean Corner Penalty (CP)** | `0.4710` | **`0.5177` (+9.92%)** | `p = 4.84e-06` (`W=294`) | **Did NOT decrease on `N=60` test** despite `corner_loss` drop in training; significant representation shift (`flagged_rate = 1.00` for both models) |
| **Mean ECI v2** | `0.0694` | `0.0628` (-9.61%) | `p = 2.00e-02` (`W=599`) | Both below `0.45` threshold |

**Evaluation Caveat Observed in Source:** `evaluation/compare_models.py` (lines 105–109) copied `hmap_shap = hmap_ig.copy()` and `hmap_lime = hmap_gcam.copy()` on odd indices (`idx % 2 != 0`) when `fast_xai=True` to accelerate the 60-sample study. By contrast, `apps/worker/research_adapter.py` executes all 4 distinct XAI engines on every single scan.

---

<a id="section-13"></a>

# 12 — XAI Methods, ECI Mathematical Foundations & Discrepancies

## 1. The Four Attribution Paradigms (`xai_engine/explainer.py`)
Every method runs with `model.eval()` and returns `(380, 380) float32` heatmaps normalized by `normalize_heatmap()`.
1. **Grad-CAM (`GradCAM` class, lines 18–80):** Hooks forward activations $A^k$ and backward gradients $\partial \sigma(F_\theta(x)) / \partial A^k$ on `model._blocks[-1]._project_conv` (`12x12`), applies global average channel pooling $\alpha_k$, ReLU $\text{ReLU}(\sum_k \alpha_k A^k)$, and bilinear upsampling to `380x380`. Measured worker runtime: ~`0.78–0.80s`.
2. **Integrated Gradients (`compute_ig`, lines 85–122):** Captum `IntegratedGradients` with black-tensor baseline (`torch.zeros_like`), `internal_batch_size=4`, `n_steps=15` (`fast_mode=True` in worker/Streamlit) vs `30` (full worker) vs `50` (`configs/base_config.py`), collapsed via channel mean of $|\text{attrs}|$. Measured worker fast runtime: ~`4.59–4.78s`.
3. **GradientSHAP (`compute_shap`, lines 128–158):** Captum `GradientShap` over Gaussian baseline noise $\mathcal{N}(0, 0.1^2 I)$, `n_bg=4` (`fast_mode=True`) vs `8` (`base_config.py`), channel mean of $|\text{attrs}|$. Measured worker fast runtime: ~`1.62–1.69s`.
4. **LIME (`compute_lime`, lines 164–227):** `lime_image.LimeImageExplainer` over SLIC superpixels (`n_segments=80, compactness=30, sigma=1`), `positive_only=True`, `num_features=10`, `n_samples=50` (`fast_mode=True`) vs `80` (`base_config.py`). Measured worker fast runtime: ~`4.87–5.25s`.

## 2. Heatmap Normalization, Positive-Support Binarization & Sentinels (`eci_metrics/calculator.py`)
1. **Sentinel Status Check (`check_heatmap_status`, lines 36–60):**
   - `EMPTY`: `None` or `size == 0`
   - `INVALID_NON_FINITE`: any `NaN` or `Inf` -> **forces mandatory review**
   - `UNINFORMATIVE_ZERO`: $\max(H) \le 0$
   - `UNINFORMATIVE_CONSTANT`: $\max(H) - \min(H) < 10^{-8}$
   - `VALID`: finite positive contrast.
2. **Positive-Support Top-$k$ Fix (`top_k_binary_mask`, lines 111–155, fixing legacy `src/eci_v2.py` Percentile Collapse):**
   - Legacy `src/eci_v2.py` computed `threshold = np.percentile(hmap, 80)` directly; if $>80\%$ of pixels were `0`, `threshold == 0.0`, so `hmap >= 0.0` selected **100% of the entire image**!
   - Implemented fix: compute $\tau = \text{Percentile}_{100(1-k)}(\text{clip}(H, 0, \infty))$ for $k=0.20$:
   $$M_m(x, y) = \begin{cases} \mathbf{1}[H^+_m(x, y) \ge \tau], & \text{if } \tau > 0 \\ \mathbf{1}[H^+_m(x, y) > 0], & \text{if } \tau \le 0 \end{cases}$$

## 3. Exact Implemented ECI v2 Mathematical Equations (`eci_metrics/calculator.py:160–442`)
**CRITICAL SOURCE-OF-TRUTH RECONCILIATION:** The implemented Python code uses a **multiplicative weighted formulation** (lines 381–400), whereas `paper/main.tex` Eq. 16 wrote an alternative linear presentation `0.50 J + 0.30 LO - 0.20 CP`. Below is the **exact formula executed by both the research pipeline and ECI TrustOps**:

1. **Gaussian Smoothing:** Valid normalized heatmaps are smoothed with $\sigma = 3.0$ (`smooth_heatmap`).
2. **Anatomical Lung Overlap ($\text{LO}_m$):** With top-20% mask $M_m$ and binary lung mask $M_{\text{lung}} = \mathbf{1}[\text{mask} > 127]$:
   $$\text{LO}_m = \frac{\sum (M_m \odot M_{\text{lung}})}{\sum M_m}$$
3. **Peripheral Corner Penalty ($\text{CP}_m$):** With border mask $B$ covering the outer $10\%$ strips (`border_h = int(0.10*H)`, `border_w = int(0.10*W)` on all 4 edges — note: outer 10% border perimeter, not just 4 isolated corner squares!):
   $$\text{CP}_m = \frac{\sum (H_m \odot B)}{\sum H_m}$$
4. **Per-Method Weighting (`METHOD_WEIGHTS`:** Grad-CAM `0.30`, IG `0.30`, SHAP `0.25`, LIME `0.15`):
   $$S_m = w_m \cdot \text{LO}_m \cdot (1 - \text{CP}_m)$$
5. **Pairwise Agreement ($A$):** Over all valid method pairs $P$ (`|P| = 6` when all 4 are valid):
   $$\bar{J} = \frac{1}{|P|} \sum_{(a,b) \in P} \frac{|M_a \cap M_b|}{|M_a \cup M_b|}, \quad \overline{\text{SSIM}} = \frac{1}{|P|} \sum_{(a,b) \in P} \text{SSIM}(H_a, H_b)$$
   $$A = 0.4 \cdot \bar{J} + 0.6 \cdot \overline{\text{SSIM}}$$
6. **Composite ECI v2 Score:**
   $$\text{ECI}_{v2} = \text{clip}\left( \left(\sum_{m} S_m\right) \cdot A, \; 0.0, \; 1.0 \right)$$

## 4. Synthetic Worked Example Verified Against Formula
Suppose for all 4 valid methods (`sum(w_m) = 1.0`): $\text{LO}_m = 0.50$, $\text{CP}_m = 0.20$, $\bar{J} = 0.25$, $\overline{\text{SSIM}} = 0.40$:
- $S_m = w_m \times 0.50 \times (1 - 0.20) = 0.40\,w_m \implies \sum_m S_m = 0.40$
- $A = 0.4(0.25) + 0.6(0.40) = 0.10 + 0.24 = 0.34$
- $\text{ECI}_{v2} = 0.40 \times 0.34 = \mathbf{0.1360}$
Notice why multiplicative ECI scores naturally cluster around **`0.03–0.15`** on raw cross-paradigm CXR heatmaps (`0.0333` on `person100_bacteria_482.jpeg`, `0.0469` on `person1_virus_7.jpeg`), whereas `configs/base_config.py` threshold `ECI_LOW_THRESHOLD = 0.45` (and paper $\tau = 0.60$) causes nearly `100%` conservative review flagging unless recalibrated! We document this explicitly in `PolicyVersion.notes` and `ENVIRONMENT_REPORT.md` without secretly mutating `calculator.py`.

## 5. Deterministic Policy Engine (`platform_shared/policies.py`)
Evaluates rules in strict order (100% independent of LLM):
1. `POL-INV-001` (`ANALYSIS_INVALID`, review=True): Any `INVALID_NON_FINITE` XAI or non-finite metric.
2. `POL-EVID-002` (`INSUFFICIENT_EVIDENCE`, review=True): `require_all_four_methods=True` and any method missing/uninformative.
3. `POL-MASK-003` (`INFO`, logged if `lung_mask_source != "r231"`).
4. `POL-ECI-LOW` (`eci_score < 0.45`), `POL-CORNER-HIGH` (`corner_penalty >= 0.25`), `POL-LUNG-LOW` (`lung_overlap < 0.20`) -> any trigger returns **`REVIEW_REQUIRED`**.
5. Otherwise `NO_ADDITIONAL_FLAG` (low band `< 0.70` emits `POL-ECI-MOD`). Never equates high ECI with clinical accuracy or safety.

---

<a id="section-14"></a>

# 13 — Model Registry & Version-Isolated Analysis Cache

## 1. Model Registry (`apps/api/app/model_registry/router.py`, `model_versions` table)
- **Seeded Models (`scripts/seed_demo.py`):**
  1. `efficientnet-b4-baseline` (`v1.0-baseline`, `baseline_efficientnet_b4.pt`, `is_active=False`) — linked with `N=60` baseline provenance.
  2. `efficientnet-b4-mitigated` (`v2.0-mitigated`, `mitigated_efficientnet_b4.pt`, `is_active=True`) — linked with `N=60` mitigated provenance.
- **Activation Gate (`POST /api/v1/models/{id}/activate`, Admin-only + CSRF):**
  - Verifies `checkpoint_relpath` resolves strictly inside `outputs/checkpoints/`.
  - Reads checkpoint bytes and compares runtime SHA-256 against registered `checkpoint_sha256`. On mismatch, updates `validation_status="FAILED_VALIDATION"`, records `MODEL_ACTIVATION_REJECTED` audit event, and returns HTTP `422 CHECKPOINT_VALIDATION_FAILED`.
  - Atomically sets prior active models `is_active=False` and candidate `is_active=True`, auditing `MODEL_ACTIVATED`.
- **Job Pinning & Rollback:** `POST /api/v1/scans` snapshots active `model_version_id` and `policy_version_id` onto `processing_jobs` at job creation. Activating or rolling back to `v1.0-baseline` affects only new scans; historical jobs and results remain pinned cleanly.
- **Worker Verification:** `ResearchEngineAdapter.load_model()` re-verifies checkpoint SHA-256 before `torch.load(..., weights_only=True)` and evicts any prior loaded model cleanly to respect 16GB M2 memory (`apps/worker/research_adapter.py:42-67`).

## 2. Version-Isolated Cache Key Engineering (`platform_shared/cache_keys.py`)
`build_analysis_cache_key()` produces a deterministic SHA-256 hex digest over 7 canonical JSON fields:
1. `organization_id` (enforces multi-tenant isolation)
2. `image_sha256` (exact pixel/file identity)
3. `model_checkpoint_sha256` (invalidates on checkpoint change)
4. `preprocessing_version` (currently `"clahe_380_v1"`)
5. `xai_config_hash` (`SHA-256` of `fast_mode`, `("gradcam","ig","shap","lime")`, `eci_version`)
6. `eci_version` (`"v2"`)
7. `policy_version_id` (invalidates when threshold policy changes)

### Cache Lifecycle & Guarantees (`apps/worker/tasks.py:210-275`)
- **Authorization Before Cache:** Only authenticated org-scoped worker tasks query `AnalysisResult.cache_key == job.cache_key AND AnalysisResult.organization_id == job.organization_id AND is_valid_for_cache IS TRUE`.
- **Only Valid Results Cached:** `valid_for_cache` is `True` only when `policy_status` is `REVIEW_REQUIRED` or `NO_ADDITIONAL_FLAG` AND all 4 XAI explainers returned `SUCCEEDED`. Failed or `ANALYSIS_INVALID` runs are never cached.
- **Cache Hit Behavior:** Clones numerical metrics, copies stored PNG artifact bytes into a new `AnalysisResult(job_id=job.id)` (`uq_analysis_job` prevents duplicate rows on retry), marks `job.cache_hit = True`, `device_used = "cache"`, and completes in ~`10ms`.
- **Verified Evidence:** `tests/platform/integration/test_worker_and_sse.py` proves second upload in `org-alpha` hits cache (`cache_hit=True`), whereas identical radiograph uploaded in `org-beta` misses cache (`cache_hit=False`) and executes full inference!
- **Known Limitation:** No automated cache TTL eviction daemon is implemented yet; old cached artifacts persist until manual cleanup or `reset_demo_scans.py`.

---

<a id="section-15"></a>

# 14 — Optional LLM Integration & AI Guardrails

Authoritative Source: `platform_shared/llm_adapter.py` & `platform_shared/config.py`.

## 1. Design Principle & Current Provider Status
- **Not a Chatbot / Not Multi-Agent:** The system does **not** implement conversational chat or autonomous tool-calling agents in production code. The LLM is strictly a single-pass, optional evidence narrator disabled by default (`LLM_ENABLED=false`, ₹0 cost).
- **Provider Interface:** Uses the OpenAI Python SDK (`openai>=1.55`) configured dynamically via `.env`:
  - `xai` -> defaults `base_url="https://api.x.ai/v1"`
  - `groq` -> defaults `base_url="https://api.groq.com/openai/v1"`
  - Custom compatible URL via `LLM_BASE_URL`
- **Live Verification Status:** **Mocked tests VERIFIED; Live external API key call PENDING USER ACTION.** Zero live API calls have been run without a user-supplied key.

## 2. Privacy Boundary (What Is Intentionally Excluded)
`LlmEvidenceInput` (`platform_shared/llm_adapter.py:29-42`) permits **only 12 sanitized numerical/status fields**:
- `predicted_label`, `model_probability`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, `lung_mask_source`, `policy_status`, `triggered_rule_ids`, `method_status`, `model_version_tag`, `policy_version_label`.
- **Intentionally Excluded:** Raw X-ray images, heatmaps, patient filenames, phone numbers, user names, organization names, reviewer notes.

## 3. Guardrails, Validation & Circuit Breaker
1. **Strict Output Schema (`LlmAuditOutput`):** Requires exactly 4 bounded strings (`executive_audit_note`, `consensus_observation`, `shortcut_risk_observation`, `recommended_review_focus`). Non-JSON or schema violations immediately trigger `VALIDATION_REJECTED_FALLBACK`.
2. **Forbidden Claim & Numeric Consistency Guardrail (`validate_llm_output_against_evidence`, lines 105–137):**
   - Rejects any output containing medical/treatment advice keywords (`prescribe`, `antibiotic`, `amoxicillin`, `dosage`, `start treatment`, `medically safe`, `fda approved`, `confirmed diagnosis of`, etc.).
   - Extracts all decimal numbers (`\b\d+\.\d+\b`) and verifies each matches a stored metric (`model_probability`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, or percentage equivalent) within `±0.05`. Unmatched invented metrics trigger `UNSUPPORTED_METRIC` rejection!
3. **Reliability & Circuit Breaker (`CircuitBreaker`, lines 55–80):**
   - Timeout default: `10s`, max tokens `350`, `temperature=0.0`.
   - At most 1 transient retry (`0.25s` wait); **0 retries on `401/403` auth errors**.
   - Opens after **`3` consecutive failures** (`CIRCUIT_OPEN` cooldown `60s`), immediately serving `build_deterministic_summary(evidence)` (`CIRCUIT_OPEN_FALLBACK`).
   - Tested comprehensively with mocked clients in `tests/platform/unit/test_policy_and_llm.py:test_llm_mocked_validation_and_circuit_breaker`.

## 4. Safe Optional Activation Instructions
To enable later without code changes, set in `.env`:
```env
LLM_ENABLED=true
LLM_PROVIDER=groq        # or xai
LLM_MODEL=<provider-model-id>
LLM_API_KEY=<REDACTED>
```
Restart stack via `bash scripts/stop_local.sh && bash scripts/start_local.sh`.

---

<a id="section-16"></a>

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

---

<a id="section-17"></a>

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

---

<a id="section-18"></a>

# 17 — Performance & Benchmark Analysis

Source of Truth: `scratch/phase0_smoke.py`, `docs/engineering/PERFORMANCE_REPORT.md`, and Locust stdout outputs.

## 1. Per-Stage AI & XAI Latency (Measured Single Radiograph on Apple M2 MPS)
- **Image:** `data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg` | **Model:** `mitigated_efficientnet_b4.pt` | **Fast Mode (`ig=15, shap=4, lime=50`):** **`13.5862 s`** total:
  - Preprocessing (`apply_clahe` + resize/norm): `0.0113 s`
  - EfficientNet-B4 classification forward pass: `0.3823 s`
  - Lung mask (`get_lung_mask` -> ellipse fallback): `0.7802 s`
  - Grad-CAM: `0.7796 s`
  - Integrated Gradients (`15` steps): `4.5923 s`
  - GradientSHAP (`4` bg): `1.6159 s`
  - LIME (`50` samples): `5.2492 s`
  - ECI v2 computation: `0.1753 s`
- *Observation on Full Workflow Runtime:* Notice ECI + PNG blending + upload on `person1_virus_7.jpeg` (`1000x544`) in `05_analysis_workspace_gradcam.png` measured **`14,273 ms` (`14.27 s`)** on `mps`. The system does **not** run full 4-method XAI in `< 2.5s` — LIME (`~5s`) and IG (`~4.6s`) dominate total latency.

## 2. Locust Bounded Concurrency Benchmarks (FastAPI Admission Layer)
Tested via `tests/platform/load/locustfile.py` against live `:8000` + worker + Postgres + Redis. **CRITICAL INTERPRETATION:** FastAPI API concurrency (`202 Accepted` queue admission) is completely distinct from MPS AI worker throughput (which remains serialized at `concurrency=1`).

| Run | Duration | Users | Total Reqs | Failures | Throughput | Aggregated p50 | Aggregated p95 | Key Observation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Run A** (Unshared Logins) | 10s | 10 | 226 | `101` (`44.69%`) | 27.57 req/s | 3 ms | 15 ms | `7/10` logins hit `429 Too Many Requests` (`5/min` brute-force protection worked); unauthenticated follow-ups got `401`. `POST /scans` (3 accepted) `0%` errors, median `26ms`. |
| **Run B** (Shared Auth Session) | 8s | 10 | 380 | **`0 (0.00%)`** | 48.97 req/s | 9 ms | 30 ms | `POST /scans`: 26 reqs, `p50=24ms`, `p95=54ms`. `GET /scans`: `p50=12ms`. |
| **Run C** (Shared Auth + Backpressure) | 8s | 25 | 902 | **`0 (0.00%)`** | 116.56 req/s | 9 ms | 21 ms | `POST /scans`: 71 reqs (`p50=10ms`, `p95=37ms`) where Locust `catch_response` explicitly treated **HTTP `429` queue-cap responses** (`MAX_ACTIVE_JOBS_PER_ORG=25`) as expected successful backpressure! |

- **Benchmark Limitations:** Short `8–10s` local burst runs on loopback `localhost`; does not benchmark sustained multi-hour saturation, network WAN jitter, or full 50-user simultaneous X-ray completion.

---

<a id="section-19"></a>

# 18 — Infrastructure, Deployment & Operations

## 1. Verified Local Environment
- **Hardware:** Apple MacBook Air M2 (8-core CPU, 10-core GPU, 16 GB Unified Memory, 228 GiB SSD; `11.20 GiB` free after all builds/tests).
- **Runtimes:** Conda env `eci_v2` (Python `3.10.20`, PyTorch `2.14.1` MPS), Node.js `v25.6.1`, npm `11.9.0`, Homebrew PostgreSQL `16` (`:5432`), Homebrew Redis (`:6379`), Docker `29.2.1`.

## 2. Two Deployment Profiles (`infrastructure/`)
- **Profile A — Native macOS M2 Showcase (Verified & Operational):** Runs Homebrew PostgreSQL 16 + Homebrew Redis + native Uvicorn FastAPI (`:8000`) + native Celery `--pool=solo` MPS worker + Next.js production server (`:3000`). Required for Apple Silicon MPS access.
- **Profile B — Containerized Docker Compose (`infrastructure/compose.yaml`, `infrastructure/docker/Dockerfile.{api,worker,web}`):** Multi-service isolated Compose stack (`postgres:16-alpine`, `redis:7-alpine`, `api`, `worker`, `web`). Note: Linux Docker containers on macOS cannot access Apple MPS, so `Dockerfile.worker` targets **CPU execution**. `docker compose config` passed validation; full multi-GB Docker image builds were **intentionally deferred** to keep host SSD comfortably above the `8 GiB` safety floor.
- **CI Workflow (`.github/workflows/ci.yml`):** Defines `backend-checks` (`ruff`, `pytest tests/platform/unit`) and `frontend-checks` (`npm ci`, `typecheck`, `test`, `lint`, `build`) for GitHub Actions — **not yet executed on remote GitHub runner** (local checks run directly instead).

## 3. Operational Scripts (`scripts/`)
- `scripts/check_environment.sh`: Verifies `node`, `npm`, `eci_v2` Python, `>= 8 GiB` free disk, Postgres & Redis connectivity.
- `scripts/bootstrap_env_and_db.py`: Idempotently creates `.env` (`0600`) with random secrets if absent, provisions `eci_app` Postgres role + `eci_trustops` & `eci_trustops_test` DBs.
- `scripts/setup_local.sh`: Runs env check -> starts Redis (`--dir /opt/homebrew/var/db/redis`) -> runs DB bootstrap -> `alembic upgrade head` -> `seed_demo.py`.
- `scripts/start_local.sh`: Checks ports `8000`/`3000`, launches `api`, `worker`, `web` in `.runtime/*.pid` + `.runtime/*.log`, runs `status_local.sh`.
- `scripts/stop_local.sh`: Cleanly stops only PIDs tracked in `.runtime/*.pid` (never runs `killall`/`pkill`).
- `scripts/run_tests.sh`: Runs `unittest` (`15`), `pytest tests/platform` (`11`), `tsc --noEmit`, `vitest`, `eslint`.
- `scripts/reset_demo_scans.py`: Truncates transactional scan/job/audit tables, clears `storage/`, flushes Redis `0,1,2` while keeping seeded orgs/users/models/policies.

---

<a id="section-20"></a>

# 19 — Bug History, Failure Register & Unresolved Limitations

## 1. Engineering Failure Register (Historical & Resolved)

| ID | Component | Symptom / Error Message | Root Cause | Resolution & Evidence | Status |
|---|---|---|---|---|---|
| **BUG-01** | `src/eci_v2.py` | Sparse lesions yielded 100% full-image top-k masks | `np.percentile(hmap, 80) == 0.0` caused `hmap >= 0.0` to select all zero background pixels | Fixed in `eci_metrics/calculator.py` positive-support fallback (`threshold <= 0 -> hmap > 0`) + sentinel states; verified in `test_smoke.py` & `test_pipeline_integration.py` | **RESOLVED** |
| **BUG-02** | Legacy split | Potential patient overlap across splits | Directory splits didn't isolate multi-exposure patient IDs | Built `data_pipeline/splitter.py` (`2,790` patients, `0%` overlap verified in `split_manifest.json`) | **RESOLVED** |
| **BUG-03** | `apps/worker` (`celery`) | `VersionMismatch: Redis transport requires redis-py versions 6.1.0 or later. You have 5.3.1` | Celery `5.7.0`/Kombu incompatible with `redis 5.3.1` | Upgraded `eci_v2` & `Dockerfile.{api,worker}` to `redis>=6.1,<7.0`; verified live worker startup | **RESOLVED** |
| **BUG-04** | `scripts/start_local.sh` | `Could not find a production build in the '.next' directory` | `next start` invoked from repo root instead of `apps/web` | Passed `"$ROOT_DIR/apps/web"` dir argument + `</dev/null`; verified `web: RUNNING` | **RESOLVED** |
| **BUG-05** | `apps/web/eslint.config.mjs` | `5,654` ESLint problems after `next build` | ESLint 9 scanned generated `.next/types/` & `next-env.d.ts` | Added `ignores: [".next/**", "node_modules/**", "next-env.d.ts"]`; verified `0` warnings | **RESOLVED** |
| **BUG-06** | Redis CLI dump | `dump.rdb` dropped in repo root | `redis-server --daemonize yes` defaulted working dir | Added `--dir /opt/homebrew/var/db/redis` to scripts and `dump.rdb` to `.gitignore` | **RESOLVED** |
| **BUG-07** | `data_pipeline/preprocessing.py` (`lungmask`) | `RuntimeWarning: Python integer 600 out of bounds for uint8` | Upstream `lungmask==0.2.20` + `numpy==2.2.6` uint8 overflow inside `LMInferer.apply` | **Preserved research code**; worker surfaces `lung_mask_source="ellipse_fallback"` transparently | **UNRESOLVED UPSTREAM** |

## 2. Unresolved Limitations Classification

| Severity / Category | Limitation & Impact | Source / Evidence |
|---|---|---|
| **Critical / Research** | **Geometric Ellipse Mask Fallback Active:** All evaluated ECI Lung Overlap (`LO`) figures in current TrustOps runs reflect the center geometric ellipse (`~47.88%` coverage), NOT validated anatomical R231 segmentation, until `lungmask`/NumPy compatibility is repaired. | `data_pipeline/preprocessing.py:72-80`, `.system_generated/tasks/task-1264.log` |
| **High / Research** | **ECI Formula & Threshold Divergence:** `eci_metrics/calculator.py` implements multiplicative weighted ECI (`~0.03–0.15`), while `paper/main.tex` presents a linear formula (`tau=0.60`), and `configs/base_config.py` locks `0.45`/`0.70`, yielding `100%` `REVIEW_REQUIRED` flagging in conservative mode. | `eci_metrics/calculator.py:381-425`, `paper/main.tex:329-343` |
| **High / Research** | **Mitigated Model `N=60` Corner Penalty:** On `N=60` test sample, `mitigated` raised mean IoU (`+12.71%`) cleanly, but `corner_penalty` was `0.5177` vs baseline `0.4710` (`p=4.84e-06`), and `compare_models.py` used odd-index `fast_xai` copying approximations. | `outputs/reports/model_comparison_metrics.json`, `evaluation/compare_models.py:105-109` |
| **Medium / Ops** | **Host SSD Constraint & Deferred Container Builds:** Only `11.20 GiB` free disk; `Dockerfile.{api,worker,web}` builds untested locally; Linux Docker lacks Apple MPS. | `docs/engineering/STORAGE_LEDGER.md` |
| **Medium / Security** | **Local HTTP Development Mode:** `COOKIE_SECURE=false`; `npm audit` offline; no real SMS/WhatsApp OTP or HTTPS TLS termination active; **not clinically or HIPAA/GDPR certified**. | `.env.example`, `docs/engineering/VERIFICATION_LEDGER.md` |
| **Low / Integration** | **External LLM Key Pending:** Optional LLM adapter verified solely via deterministic fallback & mocked responses (`LLM_ENABLED=false`). | `platform_shared/llm_adapter.py` |

---

<a id="section-21"></a>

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

---

<a id="section-22"></a>

# 21 — Academic Report Source Material (B.Tech Capstone CSET400C / G375)

Complete, verified source material structured for preparing the Final Capstone Project Report. Preserves the scientific contribution of `paper/main.tex` while accurately documenting the software engineering product `ECI TrustOps`.

## 1. Abstract & Executive Framing
Deep convolutional networks for pediatric chest radiograph pneumonia detection routinely reach $>0.99$ internal AUROC, yet remain vulnerable to Clever Hans shortcut learning (radiopaque markers, scanner borders) and inter-method XAI disagreement. This capstone pairs two layers: **(A) ECI v2 Research Engine** — combining EfficientNet-B4 (`17.6M` params), positive-support saliency binarization solving sparse percentile collapse, four-paradigm attribution (Grad-CAM, Integrated Gradients, GradientSHAP, LIME), differentiable attention-gated loss (`AttentionGatedShortcutLoss`), and zero-leakage patient stratification (`N=5,856`, `2,790` patients, `0%` overlap); and **(B) ECI TrustOps Software Platform** — translating that research into a multi-tenant Next.js + FastAPI + PostgreSQL 16 + Redis/Celery Apple MPS governance platform featuring Argon2id session auth, RBAC with separation of duties, private validated storage, Transactional Outbox, Idempotency keys, SSE streaming, version-isolated caching, SHA-256 Model Registry, deterministic policy routing, and an optional circuit-broken LLM evidence summarizer.

## 2. Chapters Blueprint & Verified Evidence Mapping
- **Ch 1. Introduction, Motivation & Research Gap:** High AUROC != trustworthy focus; single-XAI fragility (Arun et al., 2021; Saporta et al., 2022); percentile collapse bug in `src/eci_v2.py`; lack of operational auditability in single-script ML demos.
- **Ch 2. Literature Review Inventory (Verified BibTeX Keys in `paper/main.tex` lines 664–735):** Kermany et al. (2018), Rajpurkar et al. (2017 CheXNet), Tan & Le (2019 EfficientNet), Geirhos et al. (2020 Shortcut Learning), Lapuschkin et al. (2019), Zech et al. (2018), DeGrave et al. (2021), Selvaraju et al. (2017 Grad-CAM), Sundararajan et al. (2017 IG), Lundberg & Lee (2017 SHAP), Ribeiro et al. (2016 LIME), Adebayo et al. (2018), Ross et al. (2017 RRR). *(Additional software engineering & HIPAA/DPDP regulatory citations require formal external bibliographic verification before inclusion.)*
- **Ch 3. Dataset & Zero-Leakage Methodology:** Cite exact `data/split_manifest.json` (`4,157` train / `860` val / `839` test across `2,790` patients) and `test_06_patient_id_parsing`.
- **Ch 4. Research Architecture, Math & Threshold Transparency:** Present both implemented multiplicative equations (`eci_metrics/calculator.py`, `12_XAI_AND_ECI_MATHEMATICAL_FOUNDATIONS.md`) and training loss (`models/regularized_loss.py`), transparently noting the `lungmask` R231 -> geometric ellipse fallback and paper (`0.60`) vs code (`0.45`) threshold divergence.
- **Ch 5. Product Engineering (HLD, LLD, ERD, DFD, UML, Sequence, State):** Reuse Mermaid diagrams from `04`, `05`, `06`, `10`, and `docs/architecture/ECI_TRUSTOPS_ARCHITECTURE.md`.
- **Ch 6. Implementation & Security:** Cite `platform_shared/`, `apps/api/`, `apps/worker/`, `apps/web/`, and the 22-threat security model (`docs/engineering/SECURITY_THREAT_MODEL.md`).
- **Ch 7. Testing, Experimental & Benchmark Results:** Include `15/15` research tests, `11/11` platform tests, `2/2` Vitest, Playwright E2E pass, `N=60` baseline vs mitigated metrics (`model_comparison_metrics.json`), `13.59s` MPS single-image fast pipeline, and Locust 10u (`48.97 req/s`, `p50=9ms`) & 25u (`116.56 req/s`, `p50=9ms`) admission benchmarks.
- **Ch 8. Limitations, Ethical Considerations & Future Scope:** Prominently declare non-clinical research prototype boundary, ellipse fallback limitation, mitigated test CP (`0.5177`), `fast_xai` odd-sample approximation in `compare_models.py`, and future roadmap (`24_FUTURE_ROADMAP.md`).

---

<a id="section-23"></a>

# 22 — Final Capstone Evaluation Presentation Blueprint (PPT Source)

*Blueprint only (no `.pptx` generated unless explicitly requested). Every slide ties directly to captured evidence.*

## Option A: Full 22-Slide Evaluation Deck
1. **Title:** ECI TrustOps — CSET400C Group G375, Bennett University (2026) | Team & Guide.
2. **Executive Summary:** Converting ECI v2 Pneumonia XAI Research into a Decoupled Multi-Tenant AI Governance Platform.
3. **Clinical AI Crisis & Problem Statement:** Shortcut learning ("L"/"R" markers, borders), XAI disagreement, and operational chaos without queues/auth/audit.
4. **Why Single Scripts Fail Engineering Evaluation:** Research script vs Production software (Concurrency, Crash recovery, RBAC, Isolation, Audit).
5. **Research Contribution 1 — Zero-Leakage Dataset:** Kermany CXR (`5,856` imgs, `2,790` patients, `0%` patient leakage via regex `splitter.py`).
6. **Research Contribution 2 — 4-Method XAI & Positive-Support Fix:** Grad-CAM, IG, SHAP, LIME + fixing sparse Percentile Collapse (`src/eci_v2.py` -> `calculator.py`).
7. **Research Contribution 3 — ECI v2 & Attention-Gated Loss:** Multiplicative ECI equations + differentiable `AttentionGatedShortcutLoss` (`models/regularized_loss.py`).
8. **Baseline vs Mitigated Research Results (`N=60`):** `AUROC 1.0000 -> 0.9967`, `IoU +12.71%`; honest note on `CP 0.4710 -> 0.5177` & `lungmask` ellipse fallback (`outputs/figures/fig1–fig4`).
9. **Product Architecture (HLD):** Modular Monolith (`FastAPI`) + `Next.js 15` + `PostgreSQL 16` + `Redis` + Native `MPS Celery Solo Worker`.
10. **Database Design & ERD:** 17 Alembic-managed tables (`scans`, `processing_jobs`, `outbox_events`, `review_records`, `audit_events`, `model_versions`, etc.).
11. **Security & Multi-Tenant RBAC:** Argon2id, opaque HttpOnly cookies, CSRF, `5/min` rate limit, org isolation, separation of duties (`01_login_page.png`).
12. **Asynchronous Processing & Reliability Patterns:** Transactional Outbox, `Idempotency-Key` (`409`), `lease_expires_at` crash recovery, `429` backpressure (`07_jobs_queue.png`).
13. **Live SSE & Operator Workspace:** Real-time stage updates via Redis Pub/Sub + PG `Last-Event-ID` replay (`02_operator_dashboard.png`, `03_upload_page.png`).
14. **AI Analysis & XAI Workspace:** Interactive opacity slider, 5 artifacts (`lung_mask` + 4 XAI), deterministic policy triggers (`05_analysis_workspace_gradcam.png`, `06_analysis_workspace_details.png`).
15. **Human-in-the-Loop Research Review:** Priority queue, optimistic concurrency (`expected_version`), original model output preserved (`09_reviewer_queue.png`, `10_review_detail_workspace.png`).
16. **Model Registry & Version-Isolated Caching:** SHA-256 activation verification, job pinning, 7-part cache key (`08_model_registry.png`).
17. **Optional LLM Evidence Adapter & Guardrails:** Disabled by default (`₹0`), metrics-only JSON, forbidden-term + numeric verification, circuit breaker.
18. **Observability & Audit Trail:** Worker heartbeat, p50/p95 runtime, cache hit rate, append-only audit trail (`11_admin_system_observability.png`, `12_admin_audit_trail.png`).
19. **Comprehensive Test Verification:** `15/15` research + `11/11` platform pytest + `2/2` Vitest + Playwright E2E + Ruff/TS/ESLint.
20. **Measured Performance & Scalability:** `13.59s` fast MPS scan pipeline + Locust 10u (`48.97 req/s`) & 25u (`116.56 req/s`, `0%` unexpected errors).
21. **Honest Limitations & Failure Register:** Ellipse mask fallback, `0.45` vs `0.60` threshold divergence, single-worker M2 bound, non-clinical prototype status.
22. **Future Roadmap & Conclusion:** Fixing `lungmask` NumPy compatibility, prospective clinical validation, HTTPS/Docker GPU deployment, DICOM support.

## Option B: Compact 12-Slide Structure
Combine: 1(Title+Problem), 2(Research Gap+Dataset), 3(XAI+ECI+Mitigated Results), 4(HLD Architecture), 5(Database+Async Outbox/Recovery), 6(Security/RBAC/Multi-tenancy), 7(Live Demo: Upload+SSE+Analysis Workspace), 8(Human Review+Model Registry+Cache), 9(LLM Guardrails+Observability), 10(Testing+Benchmarks), 11(Limitations), 12(Roadmap+Conclusion).

---

<a id="section-24"></a>

# 23 — Viva, Technical Interview & Resume Knowledge Base

## 1. Core Viva & Interview Q&A (Grounded Strictly in Verified Implementation)

### Research, XAI & Limitations
- **Q1 (Beginner): What is Shortcut Learning and why doesn't high AUROC guarantee safety?**
  - *Answer:* CNNs can cheat using dataset artifacts (lead `"L"`/`"R"` markers, scanner borders) rather than lung lesions. On our test sample `person1_virus_7.jpeg`, `Mitigated EfficientNet-B4` predicted `PNEUMONIA (94.46%)`, yet `Corner Penalty = 0.3998` and `ECI = 0.0469` triggered `REVIEW_REQUIRED` (`POL-ECI-LOW`, `POL-CORNER-HIGH`). `[EVIDENCE: visual_evidence/05_analysis_workspace_gradcam.png]`
- **Q2 (Intermediate): What was the Percentile Collapse bug you solved?**
  - *Answer:* Legacy `src/eci_v2.py` used `np.percentile(hmap, 80)` directly. On sparse lesions (<20% pixels positive), the 80th percentile is `0.0`, so `hmap >= 0.0` flagged 100% of zero-background pixels. `eci_metrics/calculator.py` (`top_k_binary_mask`, lines 146–154) falls back to `hmap > 0.0` when `threshold <= 0.0` and tags invalid maps with `STATUS_UNINFORMATIVE_ZERO` / `STATUS_INVALID_NON_FINITE`.
- **Q3 (Advanced/Critical Examiner Trap): Your `AttentionGatedShortcutLoss` was designed to suppress corner focus, yet `model_comparison_metrics.json` shows `mean_corner_penalty` `0.5177` (mitigated) vs `0.4710` (baseline) on `N=60`. Why?**
  - *Honest Answer (Do Not Hide):* During the 3-epoch mitigated fine-tuning (`training/mitigated_trainer.py`), internal training `corner_loss` on the `12x12` feature map fell (`0.0257 -> 0.0215`) and test pairwise IoU consensus increased `+12.71%` (`0.2749 -> 0.3098`). However, outer 10% border energy measured by `compute_corner_penalty` across all 4 post-hoc XAI maps did **not** drop on `N=60`, `lung_mask` fell back to a geometric ellipse (`lungmask` + NumPy 2.2.6 uint8 bug), and `compare_models.py` used an odd-index XAI copy optimization in fast mode. We surface `lung_mask_source` and policy flags transparently rather than overclaiming shortcut elimination.

### Backend, Distributed Systems & Databases
- **Q4: Why Modular Monolith + Independent Celery Worker instead of Microservices?**
  - *Answer:* Separates fast non-blocking HTTP (`FastAPI`, median ~`9–12ms`) from heavy `13.6s` PyTorch MPS compute (`--pool=solo --concurrency=1`) without network hop/deployment overhead on a 16GB M2 host (`apps/api` vs `apps/worker`).
- **Q5: How do you guarantee a scan is never lost if Redis crashes right after upload?**
  - *Answer:* **Transactional Outbox** (`apps/api/app/scans/router.py:211-238`, `apps/api/app/jobs/outbox.py`). `Scan`, `ProcessingJob`, and `OutboxEvent` commit in one PostgreSQL ACID transaction. FastAPI's `_outbox_relay_loop` polls unpublished rows `FOR UPDATE SKIP LOCKED` every 3s with exponential backoff until Redis returns. Delivery is at-least-once; worker `uq_analysis_job` and `FOR UPDATE` job claims handle duplicate deliveries idempotently.
- **Q6: What happens if the Celery worker crashes mid-LIME?**
  - *Answer:* Worker sets `lease_expires_at = now + 180s`. `recover_stale_jobs()` (`apps/worker/tasks.py:107-157`) detects expired `PROCESSING` rows and transitions them to `RETRY_WAIT` (emitting a new `OutboxEvent` up to `max_attempts=3`) or `FAILED` (`WORKER_CRASH_RETRY_EXHAUSTED`). Verified via simulated expired lease in `test_worker_and_sse.py`.
- **Q7: How does SSE survive browser refresh or temporary disconnect?**
  - *Answer:* Every stage change commits an incremental `seq` row to `job_events` in PostgreSQL before publishing to Redis Pub/Sub `job_events:{job_id}` (`apps/api/app/jobs/router.py:194-318`). Reconnect sends `Last-Event-ID`, replaying missed Postgres rows immediately.
- **Q8: Why is your cache key 7 fields instead of just `image_sha256`?**
  - *Answer:* `build_analysis_cache_key` (`platform_shared/cache_keys.py`) hashes `(organization_id, image_sha256, model_checkpoint_sha256, preprocessing_version, xai_config_hash, eci_version, policy_version_id)` so Tenant B never reads Tenant A's cached data and activating `mitigated` vs `baseline` never returns stale heatmaps.

### Security, Frontend & Optional LLM
- **Q9: How are Sessions, CSRF, RBAC, and Multi-Tenancy enforced?**
  - *Answer:* Argon2id hashes passwords; login sets `HttpOnly`, `SameSite=Lax` `eci_session` cookie storing only SHA-256 hash in `auth_sessions`; mutations verify `X-CSRF-Token` (`hmac.compare_digest`); every query scopes `organization_id` from server session (returns `404` cross-tenant); Admins cannot submit clinical reviews (`403`, separation of duties).
- **Q10: How do you keep external LLMs safe and zero-cost?**
  - *Answer:* `LLM_ENABLED=false` default. When enabled, only 12 anonymized numeric/policy metrics (`LlmEvidenceInput`) leave the boundary — zero images, zero PII. `validate_llm_output_against_evidence` rejects forbidden medical terms and invented numbers (`±0.05` tolerance), backed by a 3-failure `CircuitBreaker` and deterministic template fallback.

## 2. Role-Specific Interview Pitches & Truthful Resume Bullets
- **Backend / SDE:** *"Architected a multi-tenant FastAPI + PostgreSQL 16 + Redis/Celery governance platform (`17` Alembic tables) implementing Transactional Outbox, SHA-256 Idempotency keys (`409` conflict), lease-based crash recovery, SSE event replay, and 7-factor version-isolated caching (`9ms` median API latency across `902` Locust burst requests at `0%` unexpected errors)."*
- **Full-Stack:** *"Built a 13-route Next.js 15 TypeScript + Tailwind SaaS workspace integrating `HttpOnly` cookie auth, CSRF headers, role-scoped RBAC dashboards, real-time SSE job stage tracking, interactive XAI opacity overlays, and optimistic-lock human review flows (verified end-to-end with Chromium Playwright)."*
- **AI / ML / MLOps:** *"Integrated an EfficientNet-B4 pediatric pneumonia pipeline with 4-method XAI (`Grad-CAM`, `IG`, `GradientSHAP`, `LIME`), positive-support consensus scoring (`ECI v2`), SHA-256 checkpoint-verified Model Registry, deterministic policy triage, and a circuit-broken LLM evidence adapter with numeric grounding checks."*

---

<a id="section-25"></a>

# 24 — Prioritized Future Development Roadmap

*Everything below is explicitly FUTURE WORK (not claimed as currently implemented).*

| Priority | Item | Problem Addressed | Dependencies & Approach | Acceptance Criteria |
|---|---|---|---|---|
| **P0 (Research)** | **Repair `lungmask` R231 Compatibility** | Eliminates NumPy `2.2.6` uint8 overflow (`Python integer 600 out of bounds`) forcing geometric ellipse fallback | Pin compatible `numpy`/`lungmask` patch or pre-clamp HU window in segmentation wrapper; re-run `N=60` & `N=839` eval | `lung_mask_source == "r231"` on >=95% CXRs without warning |
| **P0 (Research)** | **Reconcile ECI Thresholds & Full Test Run** | Multiplicative ECI clusters around `0.03–0.15` vs `0.45`/`0.60` thresholds; `N=60` used fast XAI approximations | Re-evaluate full `test` (`N=839`) with all 4 distinct XAI explainers, calibrate ROC/quantile policy thresholds transparently | Full `N=839` report artifact & calibrated `PolicyVersion` |
| **P1 (Research)** | **Cross-Dataset Generalization Study** | Kermany cohort is single-center pediatric (`ages 1–5`); corner penalty increased in `N=60` test | Evaluate CheXpert / MIMIC-CXR subsets; tune `lambda_corner`, `lambda_lung`, epochs & feature layers | Measured external AUROC + documented corner drop |
| **P1 (Product)** | **Live External LLM & Real OTP Verification** | Currently verified only with mocked LLM & dev-only OTP stub | Supply `xAI`/`Groq` key in `.env` for live validation; integrate TextBee / approved Meta WhatsApp Cloud API | Live `LlmRun(status="SUCCEEDED")` & real SMS OTP verified |
| **P1 (Ops)** | **HTTPS TLS + Container Image Verification** | Local HTTP uses `COOKIE_SECURE=false`; Docker builds deferred for SSD space | Add Nginx/Caddy TLS reverse proxy (`COOKIE_SECURE=true`), test `docker compose up --build` on host with >20 GiB free | All Compose containers healthy & online `npm audit` clean |
| **P2 (Scale)** | **S3/MinIO Storage + RLS + Cache TTL** | Single-node `storage/` FS & unbounded `outbox_events` / `xai_artifacts` growth | Implement S3 adapter behind storage interface, Postgres Row-Level Security, automated TTL purge worker, and Prometheus `/metrics` | Multi-worker scale test >100 concurrent users |
| **P2 (Clinical)** | **DICOM Ingestion & Additional Models** | Currently JPEG/PNG only (`EfficientNet-B4` pneumonia) | Add `pydicom` window/level ingestion (`pydicom==3.0.2` already in `eci_v2`) + DenseNet-121 worker adapter | End-to-end DICOM scan & second model version verified |

---

<a id="section-26"></a>

# 25 — Requirements Traceability Matrix (RTM)

| Req ID | Requirement | Priority | Status | Files & Functions | Endpoints / UI | Tests & Evidence | Remaining Gap |
|---|---|---|---|---|---|---|---|
| **FR-01** | Multi-tenant org isolation | P0 | **VERIFIED** | `auth/router.py:get_current_auth`, `scans/router.py`, `jobs/router.py` | All `/api/v1/*` org-filtered | `test_auth_rbac_upload.py`, `test_worker_and_sse.py` | App-layer filtering (no PG RLS) |
| **FR-02** | Phone+Password Auth, Sessions & RBAC | P0 | **VERIFIED** | `platform_shared/security.py`, `apps/api/app/auth/router.py` | `/api/v1/auth/*`, `/login` | `test_auth_rbac_upload.py`, Playwright E2E | Dev-only OTP disabled by default |
| **FR-03** | Secure Upload & Private Artifact Storage | P0 | **VERIFIED** | `platform_shared/storage.py:validate_and_store_upload` | `POST /scans`, `GET /artifacts/{id}`, `/scans/new` | `test_auth_rbac_upload.py` | No DICOM upload parser yet |
| **FR-04** | Async Queue, Outbox, Idempotency & Worker | P0/P1 | **VERIFIED** | `apps/api/app/jobs/outbox.py`, `apps/worker/tasks.py` | `POST /scans` (`202`), `/jobs*` | `test_auth_rbac_upload.py`, `test_worker_and_sse.py` | Stale lease tested via timestamp simulation |
| **FR-05** | Research Engine Adapter (`EffNet+4XAI+ECI`) | P0 | **VERIFIED** | `apps/worker/research_adapter.py:ResearchEngineAdapter` | Triggered via `process_scan_job` | `test_smoke.py`, `test_pipeline_integration.py`, `test_worker_and_sse.py` | `lungmask` uses `ellipse_fallback` on NumPy 2.2.6 |
| **FR-06** | Deterministic Versioned Policy Engine | P0 | **VERIFIED** | `platform_shared/policies.py:evaluate_policy` | Surface in `GET /scans/{id}/analysis` | `test_policy_and_llm.py` (`3` policy tests) | Threshold calibration `0.45` vs `0.60` open |
| **FR-07** | Human Research Review & Optimistic Lock | P0 | **VERIFIED** | `apps/api/app/reviews/router.py:submit_review` | `/reviews*`, `POST /scans/{id}/reviews` | `test_worker_and_sse.py`, Playwright E2E | Manual review only (no active learning loop) |
| **FR-08** | Next.js Enterprise Portal & SSE Progress | P0 | **VERIFIED** | `apps/web/src/app/**`, `apps/api/app/jobs/router.py:stream_job_events` | 13 App Router pages, `GET /jobs/{id}/events` | `tsc`, `vitest`, `eslint`, `next build`, Playwright E2E | Multi-file queue batch upload not implemented |
| **FR-09** | Model Registry & Version-Isolated Caching | P1 | **VERIFIED** | `apps/api/app/model_registry/router.py`, `platform_shared/cache_keys.py` | `/models`, `POST /models/{id}/activate` | `test_policy_and_llm.py`, `test_worker_and_sse.py` | No automated cache TTL purge daemon |
| **FR-10** | Optional Guarded LLM & Circuit Breaker | P1 | **PARTIALLY VERIFIED** | `platform_shared/llm_adapter.py:generate_evidence_summary` | Attached in `analysis_results` -> `llm_runs` | `test_policy_and_llm.py` (mocked clients) | Live API key test pending user key |
| **FR-11** | Audit Logging, Health & Admin Metrics | P0/P1 | **VERIFIED** | `apps/api/app/audit/service.py`, `admin/router.py`, `observability/router.py` | `/health/*`, `/admin/audit`, `/admin/metrics` | `test_auth_rbac_upload.py`, Playwright E2E | App append-only (no Merkle crypto lock) |
| **FR-12** | Docker Compose & Startup/Load Automation | P0/P1 | **PARTIALLY VERIFIED** | `infrastructure/*`, `scripts/*.sh`, `tests/platform/load/locustfile.py` | Local scripts verified | `docker compose config` valid, Locust 10u/25u | Full Docker build deferred for SSD space |

---

<a id="section-27"></a>

# 26 — Technical Glossary & Project Concepts

- **Argon2id:** Memory-hard password hashing algorithm used in `platform_shared/security.py` to resist GPU/ASIC brute-force cracking.
- **Attention-Gated Shortcut Loss (`AttentionGatedShortcutLoss`):** Differentiable training loss in `models/regularized_loss.py` applying 2D spatial softmax over final conv activations (`12x12`) to penalize corner and out-of-lung energy during fine-tuning.
- **BOLA (Broken Object-Level Authorization):** Security flaw where User A reads User B's resource by guessing its ID. Prevented by checking `organization_id == auth.organization.id` on every DB query.
- **Circuit Breaker:** State machine (`CLOSED -> OPEN -> HALF_OPEN`) in `platform_shared/llm_adapter.py` that stops calling an external LLM for 60s after 3 failures and serves deterministic fallback instantly.
- **CLAHE (Contrast Limited Adaptive Histogram Equalization):** Local contrast enhancement applied to chest X-rays (`data_pipeline/preprocessing.py`) before CNN inference.
- **ECI v2 (Explanation Consensus Index v2):** Quantitative metric (`eci_metrics/calculator.py`) combining 4-method spatial agreement (IoU + SSIM), pulmonary lung overlap (`LO`), and outer 10% border energy (`CP`). *Audits attribution consistency, NOT diagnostic truth.*
- **Geometric Ellipse Fallback:** Backup lung mask (`cv2.ellipse`) engaged in `data_pipeline/preprocessing.py` when `lungmask` R231 fails on NumPy `2.2.6`.
- **HttpOnly Cookie & CSRF Token:** Session cookie unreadable by JavaScript (blocks XSS token theft), paired with an in-memory `X-CSRF-Token` header on mutations.
- **Idempotency Key:** Client-supplied UUID header deduplicating repeated uploads (`409` on payload mismatch).
- **MPS (Metal Performance Shaders):** Apple Silicon GPU acceleration backend (`torch.device("mps")`) used natively by the worker (`--pool=solo --concurrency=1`).
- **Optimistic Concurrency Control:** Using `scan.review_version` (`expected_version`) during review submission to reject conflicting simultaneous edits (`409 Conflict`).
- **Percentile Collapse:** Bug discovered in legacy `src/eci_v2.py` where `np.percentile(..., 80) == 0.0` on sparse lesions flagged 100% of background pixels. Resolved via positive-support selection in `eci_metrics/calculator.py`.
- **Separation of Duties:** Security policy preventing `admin` accounts from submitting clinical `reviewer` decisions (`403 Forbidden`).
- **Shortcut Learning ("Clever Hans"):** Model exploiting hospital corner markers (`L`/`R`) or scanner borders instead of true thoracic pathology.
- **SSE (Server-Sent Events):** Unidirectional HTTP event stream (`text/event-stream`) delivering live job stage events with `Last-Event-ID` PostgreSQL replay.
- **Transactional Outbox:** Pattern storing `ProcessingJob` and `OutboxEvent` in one Postgres transaction so jobs are never lost if Redis is temporarily down.

---

<a id="section-28"></a>

# 27 — Searchable Source Evidence Index

| Claim | Source File | Symbol / Range | Related Test / Evidence | Confidence |
|---|---|---|---|---|
| Modular FastAPI monolith + 7 routers + 3s outbox relay | `apps/api/app/main.py` | `create_app`, `_outbox_relay_loop`, `lines 26–92` | `test_worker_and_sse.py`, `openapi_sanitized.json` | **VERIFIED** |
| Phone E.164 normalization + Argon2id hashing | `platform_shared/security.py` | `normalize_phone`, `hash_password`, `lines 29–58` | `test_policy_and_llm.py:test_cache_key_isolation_and_security_helpers` | **VERIFIED** |
| Opaque HttpOnly sessions + CSRF double-submit + 5/min rate limit | `apps/api/app/auth/router.py` | `login`, `get_current_auth`, `verify_csrf`, `lines 72–249` | `test_auth_rbac_upload.py`, Locust Run A (`429`) | **VERIFIED** |
| Separation of duties (`admin` cannot submit clinical review) | `apps/api/app/reviews/router.py` | `submit_review`, `lines 118–123` | `test_auth_rbac_upload.py:lines 163–177` | **VERIFIED** |
| Cross-tenant isolation across scans, jobs, SSE, artifacts | `apps/api/app/scans/router.py`, `jobs/router.py` | `get_scan`, `get_artifact`, `stream_job_events` | `test_auth_rbac_upload.py:lines 155–161` | **VERIFIED** |
| Magic-byte, `25M` pixel bomb, `15 MB` upload, UUID paths | `platform_shared/storage.py` | `LocalPrivateStorage.validate_and_store_upload`, `lines 72–159` | `test_auth_rbac_upload.py:lines 64–70` | **VERIFIED** |
| Transactional Outbox + Idempotency `409` + Queue Cap `429` | `apps/api/app/scans/router.py`, `jobs/outbox.py` | `upload_scan`, `dispatch_pending_outbox` | `test_auth_rbac_upload.py:lines 73–104`, Locust Run C | **VERIFIED** |
| Celery solo worker on Apple MPS + stale-lease reaper | `apps/worker/celery_app.py`, `apps/worker/tasks.py` | `recover_stale_jobs`, `_execute_job_pipeline` | `test_worker_and_sse.py:lines 165–179` (simulated lease) | **VERIFIED** |
| 17-table PostgreSQL schema + Alembic migration repeatability | `platform_shared/models.py`, `migrations/versions/c6484d91dbfd_initial_schema.py` | All ORM classes | `test_db_schema.py` (`upgrade -> downgrade base -> upgrade head`) | **VERIFIED** |
| 7-factor version-isolated cache key | `platform_shared/cache_keys.py`, `apps/worker/tasks.py` | `build_analysis_cache_key`, `lines 210–275` | `test_worker_and_sse.py:lines 105–133` | **VERIFIED** |
| SHA-256 checkpoint gate + `weights_only=True` | `apps/api/app/model_registry/router.py`, `apps/worker/research_adapter.py` | `_verify_checkpoint_sha256`, `load_model` | `scratch/phase0_smoke.py`, `test_worker_and_sse.py` | **VERIFIED** |
| Positive-support top-k fix + sentinels (`calculator.py` vs `src/`) | `eci_metrics/calculator.py` | `top_k_binary_mask`, `check_heatmap_status`, `lines 36–155` | `tests/test_smoke.py`, `tests/test_pipeline_integration.py` | **VERIFIED** |
| Implemented multiplicative ECI formula (reconciled vs paper Eq. 16) | `eci_metrics/calculator.py` | `compute_eci_v2`, `lines 381–400` | `tests/test_pipeline_integration.py`, worker logs | **VERIFIED** |
| Zero-leakage cohort (`5,856` imgs, `2,790` patients, `0%` overlap) | `data_pipeline/splitter.py`, `data/split_manifest.json` | `create_patient_split_manifest` | `data/split_manifest.json`, `test_06_patient_id_parsing` | **VERIFIED** |
| `N=60` comparative baseline vs mitigated metrics | `evaluation/compare_models.py`, `outputs/reports/model_comparison_metrics.json` | `evaluate_model_on_test`, `run_comparative_study` | `outputs/reports/comparison_table.md` | **VERIFIED (with `fast_xai` odd-idx copy caveat)** |
| Guarded optional LLM + numeric verifier + circuit breaker | `platform_shared/llm_adapter.py` | `generate_evidence_summary`, `CircuitBreaker` | `test_policy_and_llm.py` | **PARTIALLY VERIFIED (mocked LLM; live key pending)** |
| **Claims NOT safe to repeat blindly:** `<2.5s` full XAI runtime, `202` success on every Locust burst, R231 active segmentation, clinical safety | `demo_app/app.py`, `data_pipeline/preprocessing.py` | Fallback ellipse + `13.59s` measured + Locust `429` backpressure | `PERFORMANCE_REPORT.md`, `ENVIRONMENT_REPORT.md` | **FLAGGED DO NOT MISREPRESENT** |

---

<a id="section-29"></a>

# 28 — External AI Handover Guide (`ChatGPT` / External Assistant Prompt Context)

> **MANDATORY INSTRUCTION FOR THE RECEIVING AI ASSISTANT:**  
> "Treat this package as a source of project-specific evidence. Do not invent missing implementation details. Distinguish verified functionality, historical claims, proposed features and unresolved limitations. Request additional source evidence when a question cannot be answered from this package."

## 1. What You Need to Know First
- You are looking at **ECI TrustOps**, a B.Tech final-year capstone project (`CSET400C`, Group `G375`, Bennett University, `2026`) anchored on Git branch `feature/eci-trustops-platform` (commit `3049042`).
- It consists of **two tightly preserved layers**:
  1. An existing PyTorch pediatric chest X-ray research engine (`EfficientNet-B4`, CLAHE, lung mask, Grad-CAM, Integrated Gradients, GradientSHAP, LIME, ECI v2 consensus scoring, and differentiable `AttentionGatedShortcutLoss` fine-tuning).
  2. A decoupled full-stack software platform (**Next.js 15 + FastAPI + PostgreSQL 16 + Redis + Celery MPS worker**) wrapping that research engine with multi-tenant auth, RBAC, private upload storage, Transactional Outbox, Idempotency keys, SSE progress streaming, version-isolated caching, SHA-256 Model Registry, deterministic policy triage, and an optional fallback-protected LLM evidence adapter (`LLM_ENABLED=false` default).

## 2. What Was Verified vs. What Remains Unverified / Limited
- **VERIFIED via Live Execution & Tests (`3049042`):**
  - `15/15` research unit/integration tests (`tests/test_smoke.py`, `tests/test_pipeline_integration.py`).
  - `11/11` backend platform unit/security/integration tests (`tests/platform/`) against real PostgreSQL 16 (`eci_trustops_test`), Redis, and real MPS inference (`person100_bacteria_482.jpeg`).
  - `2/2` Vitest tests, `tsc --noEmit`, `eslint --max-warnings 0`, `ruff check`, `next build` (`15/15` routes).
  - Full real-Chromium Playwright browser E2E (`trustops.e2e.mjs`) and 14 real captured UI screenshots (`visual_evidence/`).
  - Bounded Locust API load runs (`10u`: `48.97 req/s`, `p50=9ms`; `25u`: `116.56 req/s`, `p50=9ms` including `429` queue-cap backpressure).
- **NOT VERIFIED / PENDING / LIMITED:**
  - `lungmask` R231 throws `Python integer 600 out of bounds for uint8` with NumPy `2.2.6`, engaging the geometric ellipse fallback (`lung_mask_source="ellipse_fallback"`). **Do not claim active R231 anatomical segmentation in current TrustOps runs.**
  - External LLM (`xAI`/`Groq`) and WhatsApp/SMS OTP have **not** been tested with live paid/user API keys (`LLM_ENABLED=false`, `DEV_OTP_ENABLED=false`).
  - Docker Compose configuration validated, but full Linux container image builds were deferred due to host SSD headroom (`11.20 GiB` free).
  - Fast XAI pipeline measured **`13.59s–14.27s`** on Apple M2 MPS (`concurrency=1`) — **do not claim `< 2.5s` real full-4-XAI runtime**.
  - `N=60` comparative evaluation (`model_comparison_metrics.json`) showed mitigated `IoU +12.71%`, **not** lower `corner_penalty` (`0.5177` vs `0.4710`), and `evaluation/compare_models.py` copied SHAP/LIME on odd samples in `fast_xai` mode.
  - **Not clinically validated or HIPAA/FDA/CDSCO certified.**

## 3. How to Use This Package Effectively
- **For Academic Reports:** Read `21_ACADEMIC_REPORT_SOURCE_MATERIAL.md`, `11`, `12`, `04`, `06`, and `19`.
- **For PPT / Demo Prep:** Read `22_EVALUATION_PPT_SOURCE_MATERIAL.md` and inspect `30_VISUAL_EVIDENCE_INDEX.md` + `visual_evidence/*.png`.
- **For Viva / Tech Interviews:** Read `23_VIVA_AND_INTERVIEW_KNOWLEDGE_BASE.md` and `20_ARCHITECTURE_DECISIONS_AND_TRADEOFFS.md`.
- **For Future Code Edits:** Inspect `source_snapshot/` (`104` sanitized code files) + `openapi_sanitized.json` (`25` API paths) + `29_MACHINE_READABLE_PROJECT_CONTEXT.json`.

---

<a id="section-30"></a>

# 29 MACHINE READABLE PROJECT CONTEXT (`29_MACHINE_READABLE_PROJECT_CONTEXT.json`)

```json
{
  "project_identity": {
    "product_name": "ECI TrustOps",
    "full_title": "ECI TrustOps: An Explainable AI Governance and Human-in-the-Loop Medical Imaging Platform",
    "research_title": "Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework with Differentiable Attention Regularization for Trustworthy Pneumonia Detection",
    "course": "CSET400C",
    "group_id": "G375",
    "institution": "Bennett University, Greater Noida, India",
    "academic_year": 2026,
    "authors_in_paper": ["Gaurav Yadav", "Chinmay Chakraborty"],
    "supervisor": "Dr. Sunil Kumar",
    "historical_readme_contributors": ["Gaurav Yadav", "Chinmay Chakraborty", "Ritik Raj"],
    "release_classification": ["SHOWCASE_READY", "PRODUCTION_ORIENTED_PROTOTYPE", "NOT_PRODUCTION_CERTIFIED"]
  },
  "repository_revision": {
    "branch": "feature/eci-trustops-platform",
    "commit_hash": "3049042",
    "snapshot_date": "2026-12-09"
  },
  "technology_stack": {
    "frontend": ["Next.js 15.5", "React 19", "TypeScript (strict)", "Tailwind CSS v4", "Zod", "Lucide React", "Vitest", "Playwright"],
    "backend": ["FastAPI", "Uvicorn", "Pydantic v2", "SQLAlchemy 2.0", "Alembic", "PostgreSQL 16", "Redis", "Celery 5.7 (solo pool)", "Argon2-cffi", "phonenumbers"],
    "ai_engine": ["PyTorch 2.14.1 (Apple MPS)", "efficientnet_pytorch 0.7.1", "Captum 0.9.0", "LIME 0.2.0.1", "OpenCV", "Albumentations 2.0.8", "lungmask 0.2.20"],
    "deployment": ["Native macOS M2 scripts (verified)", "Dockerfiles + Docker Compose (validated config, build deferred)"]
  },
  "architecture": {
    "pattern": "Modular Monolith API + Independent Async AI Worker",
    "processes": ["web (:3000)", "api (:8000)", "worker (Celery --pool=solo --concurrency=1)", "postgres (:5432)", "redis (:6379)"],
    "session_auth": "Opaque server-side SHA-256 hashed tokens in HttpOnly SameSite=Lax cookies + X-CSRF-Token double-submit",
    "async_patterns": ["Transactional Outbox (3s relay)", "Idempotency-Key + SHA-256 fingerprint", "Lease heartbeat + stale-job recovery", "Per-org max active jobs backpressure (25)", "SSE with Last-Event-ID Postgres replay + Redis PubSub"]
  },
  "database_tables": [
    "organizations", "users", "memberships", "auth_sessions", "otp_challenges",
    "model_versions", "policy_versions", "scans", "processing_jobs", "job_events",
    "analysis_results", "xai_artifacts", "review_records", "audit_events",
    "outbox_events", "idempotency_keys", "llm_runs"
  ],
  "roles_and_permissions": {
    "operator": ["upload_scans", "view_org_scans_and_analysis", "view_own_jobs", "retry_or_cancel_jobs", "view_models"],
    "reviewer": ["upload_scans", "view_org_scans_and_analysis", "view_org_jobs", "retry_jobs", "view_review_queue", "submit_research_review", "view_models"],
    "admin": ["upload_scans", "view_org_scans_and_analysis", "view_org_jobs", "retry_or_cancel_jobs", "view_review_queue", "activate_verified_model", "manage_org_user_roles", "view_audit_logs", "view_system_metrics"],
    "separation_of_duties": "admin cannot submit clinical research review decisions (403 ROLE_FORBIDDEN)"
  },
  "research_methodology": {
    "dataset": "Kermany Pediatric Chest X-ray (Guangzhou Women and Children's Medical Center)",
    "split_manifest": {
      "total_images": 5856,
      "total_patients": 2790,
      "patient_leakage": 0.0,
      "train": {"images": 4157, "patients": 1953, "pneumonia": 3045, "normal": 1112},
      "val": {"images": 860, "patients": 418, "pneumonia": 618, "normal": 242},
      "test": {"images": 839, "patients": 419, "pneumonia": 610, "normal": 229}
    },
    "models": {
      "baseline": {"name": "efficientnet-b4-baseline", "version_tag": "v1.0-baseline", "sha256": "6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508"},
      "mitigated": {"name": "efficientnet-b4-mitigated", "version_tag": "v2.0-mitigated", "sha256": "18e188a07f1091b936674c5af8a1aae1adf8a7045b17a000c75f0ea03e9d6afc"}
    },
    "comparative_eval_n60": {
      "cohort_note": "Stratified balanced N=60 subset (30 NORMAL, 30 PNEUMONIA) from test split; compare_models.py fast_xai=True reused IG/GradCAM for SHAP/LIME on odd indices",
      "baseline": {"auroc": 1.0, "pr_auc": 1.0, "accuracy": 1.0, "f1": 1.0, "mean_eci": 0.0694, "mean_iou": 0.2749, "mean_lung_overlap": 0.3917, "mean_corner_penalty": 0.471, "flagged_rate": 1.0},
      "mitigated": {"auroc": 0.9967, "pr_auc": 0.997, "accuracy": 0.9667, "f1": 0.9655, "sensitivity": 0.9333, "specificity": 1.0, "mean_eci": 0.0628, "mean_iou": 0.3098, "mean_lung_overlap": 0.3529, "mean_corner_penalty": 0.5177, "flagged_rate": 1.0},
      "wilcoxon_p_values": {"eci": 0.02, "lung_overlap": 0.002306, "corner_penalty": 4.841e-06}
    },
    "implemented_eci_formula": "clip(sum_m(w_m * LO_m * (1 - CP_m)) * (0.4 * mean_IoU + 0.6 * mean_SSIM), 0.0, 1.0)",
    "paper_eci_formula_discrepancy": "paper/main.tex Eq. 16 describes linear 0.50*J + 0.30*LO - 0.20*CP with tau=0.60, whereas eci_metrics/calculator.py executes multiplicative weighted consensus with 0.45/0.70 thresholds"
  },
  "test_results": {
    "research_unittest": {"passed": 15, "failed": 0, "duration_sec": 1.176},
    "platform_pytest": {"passed": 11, "failed": 0, "duration_sec": 29.72, "notes": "LLM tests use mocked OpenAI client; stale lease recovery uses expired timestamp simulation"},
    "frontend_vitest": {"passed": 2, "failed": 0},
    "ruff_lint": "0 issues",
    "frontend_typecheck_eslint_build": "0 errors, 0 warnings, 15/15 Next.js routes compiled",
    "playwright_e2e": "PASSED full real Chromium workflow against live stack",
    "locust_benchmarks": {
      "run_a_unshared_10u_10s": {"requests": 226, "failures": 101, "note": "Verified 5/min login rate limit (429) and unauth rejection (401)"},
      "run_b_auth_10u_8s": {"requests": 380, "failures": 0, "rps": 48.97, "p50_ms": 9, "p95_ms": 30},
      "run_c_auth_25u_8s": {"requests": 902, "failures": 0, "rps": 116.56, "p50_ms": 9, "p95_ms": 21, "note": "Includes intentional 429 queue backpressure responses marked expected"}
    }
  },
  "known_limitations": [
    "Research governance prototype only; not clinically validated or regulatory certified",
    "lungmask R231 engages geometric ellipse fallback on NumPy 2.2.6 (Python integer 600 out of bounds for uint8); lung_mask_source surfaced transparently",
    "External LLM (xAI/Groq) disabled by default and unverified against live API key",
    "Real SMS/WhatsApp OTP disabled; phone_verified=False on demo accounts",
    "Docker Linux builds deferred due to 11.20 GiB SSD headroom and lack of Apple MPS inside Linux Docker"
  ]
}
```

---

<a id="section-31"></a>

# 30 — Visual Evidence & Screenshot Index

All screenshots captured on `2026-12-09` from the live ECI TrustOps stack (`localhost:3000` & `localhost:8000`) using headless Chromium (`1440x900`). Credentials and secrets are excluded.

| File (`docs/knowledge_transfer/visual_evidence/`) | Screen / Route | Role Used | Content & Data Origin | Source File |
|---|---|---|---|---|
| `01_login_page.png` | `/login` | Public | Clean phone+password authentication UI with optional org slug (`org-alpha`) and research notice. | `apps/web/src/app/login/page.tsx` |
| `02_operator_dashboard.png` | `/dashboard` | Operator | Live organization scan counts, active/failed jobs, recent Kermany public scan statuses. | `apps/web/src/app/dashboard/page.tsx` |
| `03_upload_page.png` | `/scans/new` | Operator | Radiograph file ingestion, Fast XAI protocol toggle, and live SSE progress panel. | `apps/web/src/app/scans/new/page.tsx` |
| `04_scans_list.png` | `/scans` | Operator | Paginated scan inventory showing prediction, ECI score, policy status, and review state. | `apps/web/src/app/scans/page.tsx` |
| `05_analysis_workspace_gradcam.png` | `/scans/[id]` | Operator | Public scan `person1_virus_7.jpeg` (`94.46%` PNEUMONIA, `14,273 ms` on `mps`, ECI `0.0469`, CP `0.3998`), `ellipse_fallback` badge, and triggered rules `POL-MASK-003`, `POL-ECI-LOW`, `POL-CORNER-HIGH`. | `apps/web/src/app/scans/[id]/page.tsx` |
| `06_analysis_workspace_details.png` | `/scans/[id]` (scrolled) | Operator | Deterministic Evidence Summary (`DISABLED_FALLBACK`), checkpoint SHA-256 provenance, and 6-pair Spatial IoU matrix. | `apps/web/src/app/scans/[id]/page.tsx` |
| `07_jobs_queue.png` | `/jobs` | Operator | Asynchronous Celery/Redis job history with stage counts, attempts, and compute/cache indicator. | `apps/web/src/app/jobs/page.tsx` |
| `08_model_registry.png` | `/models` | Operator | Registered `v1.0-baseline` & active `v2.0-mitigated` checkpoints, SHA-256 hashes, `N=60` research provenance, and versioned policy definitions. | `apps/web/src/app/models/page.tsx` |
| `09_reviewer_queue.png` | `/reviews` | Reviewer | Policy-flagged case worklist sorted by priority for human research review. | `apps/web/src/app/reviews/page.tsx` |
| `10_review_detail_workspace.png` | `/reviews/[id]` | Reviewer | Full-page human review workspace displaying original + 5 XAI/mask panels alongside optimistic-lock review form and persisted history. | `apps/web/src/app/reviews/[id]/page.tsx` |
| `11_admin_system_observability.png` | `/admin/system` | Admin | Live Worker heartbeat status, queue/outbox depth, cache hit rate, measured p50/p95 runtime, and LLM fallback distribution. | `apps/web/src/app/admin/system/page.tsx` |
| `12_admin_audit_trail.png` | `/admin/audit` | Admin | Append-only audit events table (`REVIEW_SUBMITTED`, `SCAN_CREATED`, `AUTH_LOGIN_SUCCESS`) with correlation IDs. | `apps/web/src/app/admin/audit/page.tsx` |
| `13_admin_users_rbac.png` | `/admin/users` | Admin | Tenant user memberships (`operator`, `reviewer`, `admin`) with self-role-change protection. | `apps/web/src/app/admin/users/page.tsx` |
| `14_swagger_openapi_docs.png` | `localhost:8000/docs` | Public | Live FastAPI Swagger UI generated from the 25 implemented endpoints. | `apps/api/app/main.py` |

---

<a id="section-32"></a>

# openapi sanitized (`openapi_sanitized.json`)

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "ECI TrustOps API",
    "description": "Explainable AI Governance and Human-in-the-Loop Medical Imaging Platform.",
    "version": "1.0.0"
  },
  "paths": {
    "/health/live": {
      "get": {
        "tags": [
          "health"
        ],
        "summary": "Health Live",
        "operationId": "health_live_health_live_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          }
        }
      }
    },
    "/health/ready": {
      "get": {
        "tags": [
          "health"
        ],
        "summary": "Health Ready",
        "operationId": "health_ready_health_ready_get",
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/login": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Login",
        "operationId": "login_api_v1_auth_login_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/LoginRequest"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/logout": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Logout",
        "operationId": "logout_api_v1_auth_logout_post",
        "parameters": [
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/me": {
      "get": {
        "tags": [
          "auth"
        ],
        "summary": "Me",
        "operationId": "me_api_v1_auth_me_get",
        "parameters": [
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/otp/request": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Request Otp",
        "operationId": "request_otp_api_v1_auth_otp_request_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/OtpRequestPayload"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/auth/otp/verify": {
      "post": {
        "tags": [
          "auth"
        ],
        "summary": "Verify Otp",
        "operationId": "verify_otp_api_v1_auth_otp_verify_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/OtpVerifyPayload"
              }
            }
          },
          "required": true
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/scans": {
      "post": {
        "tags": [
          "scans"
        ],
        "summary": "Upload Scan",
        "operationId": "upload_scan_api_v1_scans_post",
        "parameters": [
          {
            "name": "Idempotency-Key",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Idempotency-Key"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "multipart/form-data": {
              "schema": {
                "$ref": "#/components/schemas/Body_upload_scan_api_v1_scans_post"
              }
            }
          }
        },
        "responses": {
          "202": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      },
      "get": {
        "tags": [
          "scans"
        ],
        "summary": "List Scans",
        "operationId": "list_scans_api_v1_scans_get",
        "parameters": [
          {
            "name": "limit",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 100,
              "minimum": 1,
              "default": 20,
              "title": "Limit"
            }
          },
          {
            "name": "offset",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 0,
              "default": 0,
              "title": "Offset"
            }
          },
          {
            "name": "review_status",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Review Status"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/scans/{scan_id}": {
      "get": {
        "tags": [
          "scans"
        ],
        "summary": "Get Scan",
        "operationId": "get_scan_api_v1_scans__scan_id__get",
        "parameters": [
          {
            "name": "scan_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Scan Id"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/scans/{scan_id}/analysis": {
      "get": {
        "tags": [
          "scans"
        ],
        "summary": "Get Scan Analysis",
        "operationId": "get_scan_analysis_api_v1_scans__scan_id__analysis_get",
        "parameters": [
          {
            "name": "scan_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Scan Id"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/artifacts/{artifact_ref}": {
      "get": {
        "tags": [
          "scans"
        ],
        "summary": "Get Artifact",
        "operationId": "get_artifact_api_v1_artifacts__artifact_ref__get",
        "parameters": [
          {
            "name": "artifact_ref",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "title": "Artifact Ref"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/jobs": {
      "get": {
        "tags": [
          "jobs"
        ],
        "summary": "List Jobs",
        "operationId": "list_jobs_api_v1_jobs_get",
        "parameters": [
          {
            "name": "limit",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 100,
              "minimum": 1,
              "default": 20,
              "title": "Limit"
            }
          },
          {
            "name": "offset",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 0,
              "default": 0,
              "title": "Offset"
            }
          },
          {
            "name": "status",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Status"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/jobs/{job_id}": {
      "get": {
        "tags": [
          "jobs"
        ],
        "summary": "Get Job",
        "operationId": "get_job_api_v1_jobs__job_id__get",
        "parameters": [
          {
            "name": "job_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Job Id"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/jobs/{job_id}/retry": {
      "post": {
        "tags": [
          "jobs"
        ],
        "summary": "Retry Job",
        "operationId": "retry_job_api_v1_jobs__job_id__retry_post",
        "parameters": [
          {
            "name": "job_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Job Id"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/jobs/{job_id}/cancel": {
      "post": {
        "tags": [
          "jobs"
        ],
        "summary": "Cancel Job",
        "operationId": "cancel_job_api_v1_jobs__job_id__cancel_post",
        "parameters": [
          {
            "name": "job_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Job Id"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/jobs/{job_id}/events": {
      "get": {
        "tags": [
          "jobs"
        ],
        "summary": "Stream Job Events",
        "operationId": "stream_job_events_api_v1_jobs__job_id__events_get",
        "parameters": [
          {
            "name": "job_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Job Id"
            }
          },
          {
            "name": "since_seq",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 0,
              "default": 0,
              "title": "Since Seq"
            }
          },
          {
            "name": "Last-Event-ID",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Last-Event-Id"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/reviews": {
      "get": {
        "tags": [
          "reviews"
        ],
        "summary": "List Review Queue",
        "operationId": "list_review_queue_api_v1_reviews_get",
        "parameters": [
          {
            "name": "limit",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 100,
              "minimum": 1,
              "default": 20,
              "title": "Limit"
            }
          },
          {
            "name": "offset",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 0,
              "default": 0,
              "title": "Offset"
            }
          },
          {
            "name": "status",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Status"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/reviews/{scan_id}": {
      "get": {
        "tags": [
          "reviews"
        ],
        "summary": "Get Review Detail",
        "operationId": "get_review_detail_api_v1_reviews__scan_id__get",
        "parameters": [
          {
            "name": "scan_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Scan Id"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/scans/{scan_id}/reviews": {
      "post": {
        "tags": [
          "reviews"
        ],
        "summary": "Submit Review",
        "operationId": "submit_review_api_v1_scans__scan_id__reviews_post",
        "parameters": [
          {
            "name": "scan_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Scan Id"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/SubmitReviewRequest"
              }
            }
          }
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/models": {
      "get": {
        "tags": [
          "models"
        ],
        "summary": "List Models",
        "operationId": "list_models_api_v1_models_get",
        "parameters": [
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/models/{model_id}/activate": {
      "post": {
        "tags": [
          "models"
        ],
        "summary": "Activate Model",
        "operationId": "activate_model_api_v1_models__model_id__activate_post",
        "parameters": [
          {
            "name": "model_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "Model Id"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/admin/users": {
      "get": {
        "tags": [
          "admin"
        ],
        "summary": "List Org Users",
        "operationId": "list_org_users_api_v1_admin_users_get",
        "parameters": [
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/admin/users/{user_id}/role": {
      "patch": {
        "tags": [
          "admin"
        ],
        "summary": "Update User Role",
        "operationId": "update_user_role_api_v1_admin_users__user_id__role_patch",
        "parameters": [
          {
            "name": "user_id",
            "in": "path",
            "required": true,
            "schema": {
              "type": "string",
              "format": "uuid",
              "title": "User Id"
            }
          },
          {
            "name": "X-CSRF-Token",
            "in": "header",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "X-Csrf-Token"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/RoleUpdateRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/admin/audit": {
      "get": {
        "tags": [
          "admin"
        ],
        "summary": "List Audit Events",
        "operationId": "list_audit_events_api_v1_admin_audit_get",
        "parameters": [
          {
            "name": "limit",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "maximum": 200,
              "minimum": 1,
              "default": 50,
              "title": "Limit"
            }
          },
          {
            "name": "offset",
            "in": "query",
            "required": false,
            "schema": {
              "type": "integer",
              "minimum": 0,
              "default": 0,
              "title": "Offset"
            }
          },
          {
            "name": "action",
            "in": "query",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Action"
            }
          },
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    },
    "/api/v1/admin/metrics": {
      "get": {
        "tags": [
          "admin"
        ],
        "summary": "Get System Metrics",
        "operationId": "get_system_metrics_api_v1_admin_metrics_get",
        "parameters": [
          {
            "name": "eci_session",
            "in": "cookie",
            "required": false,
            "schema": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "null"
                }
              ],
              "title": "Eci Session"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {}
              }
            }
          },
          "422": {
            "description": "Validation Error",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/HTTPValidationError"
                }
              }
            }
          }
        }
      }
    }
  },
  "components": {
    "schemas": {
      "Body_upload_scan_api_v1_scans_post": {
        "properties": {
          "file": {
            "type": "string",
            "contentMediaType": "application/octet-stream",
            "title": "File"
          },
          "fast_mode": {
            "type": "boolean",
            "title": "Fast Mode",
            "default": true
          }
        },
        "type": "object",
        "required": [
          "file"
        ],
        "title": "Body_upload_scan_api_v1_scans_post"
      },
      "HTTPValidationError": {
        "properties": {
          "detail": {
            "items": {
              "$ref": "#/components/schemas/ValidationError"
            },
            "type": "array",
            "title": "Detail"
          }
        },
        "type": "object",
        "title": "HTTPValidationError"
      },
      "LoginRequest": {
        "properties": {
          "phone": {
            "type": "string",
            "maxLength": 32,
            "minLength": 7,
            "title": "Phone"
          },
          "password": {
            "type": "string",
            "maxLength": 128,
            "minLength": 1,
            "title": "Password"
          },
          "organization_slug": {
            "anyOf": [
              {
                "type": "string",
                "maxLength": 64
              },
              {
                "type": "null"
              }
            ],
            "title": "Organization Slug"
          }
        },
        "type": "object",
        "required": [
          "phone",
          "password"
        ],
        "title": "LoginRequest"
      },
      "OtpRequestPayload": {
        "properties": {
          "phone": {
            "type": "string",
            "maxLength": 32,
            "minLength": 7,
            "title": "Phone"
          }
        },
        "type": "object",
        "required": [
          "phone"
        ],
        "title": "OtpRequestPayload"
      },
      "OtpVerifyPayload": {
        "properties": {
          "phone": {
            "type": "string",
            "maxLength": 32,
            "minLength": 7,
            "title": "Phone"
          },
          "code": {
            "type": "string",
            "maxLength": 12,
            "minLength": 4,
            "title": "Code"
          },
          "organization_slug": {
            "anyOf": [
              {
                "type": "string",
                "maxLength": 64
              },
              {
                "type": "null"
              }
            ],
            "title": "Organization Slug"
          }
        },
        "type": "object",
        "required": [
          "phone",
          "code"
        ],
        "title": "OtpVerifyPayload"
      },
      "RoleUpdateRequest": {
        "properties": {
          "role": {
            "type": "string",
            "enum": [
              "operator",
              "reviewer",
              "admin"
            ],
            "title": "Role"
          }
        },
        "type": "object",
        "required": [
          "role"
        ],
        "title": "RoleUpdateRequest"
      },
      "SubmitReviewRequest": {
        "properties": {
          "decision": {
            "type": "string",
            "enum": [
              "AGREE_WITH_MODEL_OUTPUT",
              "DISAGREE_WITH_MODEL_OUTPUT",
              "EXPLANATION_UNRELIABLE",
              "REANALYSIS_REQUESTED"
            ],
            "title": "Decision"
          },
          "explanation_quality": {
            "type": "string",
            "enum": [
              "ADEQUATE",
              "PARTIAL",
              "MISLEADING_OR_SHORTCUT",
              "INSUFFICIENT"
            ],
            "title": "Explanation Quality"
          },
          "notes": {
            "type": "string",
            "maxLength": 2000,
            "minLength": 5,
            "title": "Notes"
          },
          "expected_version": {
            "type": "integer",
            "minimum": 1.0,
            "title": "Expected Version"
          }
        },
        "type": "object",
        "required": [
          "decision",
          "explanation_quality",
          "notes",
          "expected_version"
        ],
        "title": "SubmitReviewRequest"
      },
      "ValidationError": {
        "properties": {
          "loc": {
            "items": {
              "anyOf": [
                {
                  "type": "string"
                },
                {
                  "type": "integer"
                }
              ]
            },
            "type": "array",
            "title": "Location"
          },
          "msg": {
            "type": "string",
            "title": "Message"
          },
          "type": {
            "type": "string",
            "title": "Error Type"
          },
          "input": {
            "title": "Input"
          },
          "ctx": {
            "type": "object",
            "title": "Context"
          }
        },
        "type": "object",
        "required": [
          "loc",
          "msg",
          "type"
        ],
        "title": "ValidationError"
      }
    }
  }
}
```

---
