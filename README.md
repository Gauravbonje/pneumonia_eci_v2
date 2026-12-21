# ECI TrustOps — Explainable AI Governance & Human-in-the-Loop Medical Imaging Platform

> **Academic Context:** B.Tech Final-Year Capstone Project (`CSET400C`, Group `G375`) — Bennett University, Greater Noida, India  
> **Research Notice:** ECI TrustOps is an academic research & AI governance prototype wrapping the **ECI v2** pediatric chest radiography engine. It is **not** a clinically validated medical device, has no regulatory clearance (FDA/CDSCO/CE), and must **never** be used for medical diagnosis or treatment decisions.

---

## Overview

Deep neural networks on chest radiographs frequently achieve high internal AUROC (`> 0.99`) by exploiting **shortcut learning** (*Clever Hans* artifacts such as corner laterality markers or scanner borders), while individual post-hoc XAI methods (`Grad-CAM`, `Integrated Gradients`, `GradientSHAP`, `LIME`) often spatially disagree.

**ECI TrustOps** preserves and wraps our PyTorch **Explanation Consensus Index v2 (ECI v2)** research engine inside an asynchronous, multi-tenant, auditable software platform:

- **Decoupled 3-Process Architecture:** Next.js 15 frontend (`:3000`) + FastAPI modular monolith (`:8000`) + Redis-backed Celery AI worker running natively on Apple Silicon **MPS** (`--pool=solo --concurrency=1`).
- **Explainability Consensus & Governance:** Runs all 4 distinct XAI paradigms (`Grad-CAM`, `Integrated Gradients`, `GradientSHAP`, `LIME`), computes anatomical grounding & peripheral corner penalties, evaluates deterministic policy triage rules, and routes flagged cases into a human-in-the-loop review queue.
- **Enterprise Engineering Controls:** PostgreSQL 16 + Alembic (`17` relational tables), opaque `HttpOnly` cookie sessions (`Argon2id` + double-submit CSRF), organization-level multi-tenancy, 3-role RBAC with separation of duties, Transactional Outbox (`3s` relay), `Idempotency-Key` protection, Server-Sent Events (`SSE`) with PostgreSQL `Last-Event-ID` replay, SHA-256 Model Registry, and version-isolated result caching.
- **Optional Guarded LLM Summary:** Disabled by default (`LLM_ENABLED=false`). Core classification, XAI generation, ECI scoring, and policy triage run 100% deterministically offline without external API keys.

---

## Platform UI Visual Evidence

Captured live via automated Chromium Playwright verification against the running stack:

| Authentication & Access Control | Operator Overview & Telemetry |
| :---: | :---: |
| ![Login Portal](docs/knowledge_transfer/visual_evidence/01_login_page.png) | ![Operator Dashboard](docs/knowledge_transfer/visual_evidence/02_operator_dashboard.png) |

| 4-Method XAI & ECI Audit Workspace | Human-in-the-Loop Research Review |
| :---: | :---: |
| ![Analysis Workspace](docs/knowledge_transfer/visual_evidence/05_analysis_workspace_gradcam.png) | ![Review Detail](docs/knowledge_transfer/visual_evidence/10_review_detail_workspace.png) |

| SHA-256 Model Registry | System Observability & Queue Health |
| :---: | :---: |
| ![Model Registry](docs/knowledge_transfer/visual_evidence/08_model_registry.png) | ![System Observability](docs/knowledge_transfer/visual_evidence/11_admin_system_observability.png) |

---

## System Architecture

```mermaid
flowchart LR
    U[Next.js 15 Web UI :3000] -->|HTTPS / HttpOnly Cookies + CSRF| API[FastAPI Modular Monolith :8000]
    API -->|ACID Transactions & Audit Log| PG[(PostgreSQL 16 - 17 Tables)]
    API -->|202 Accepted + Transactional Outbox| RD[(Redis Queue & PubSub)]
    RD -->|Consume Jobs + Publish SSE| W[Celery Solo Worker - Apple M2 MPS]
    W -->|SHA-256 Load| CKPT[(PyTorch Checkpoints .pt)]
    W -->|Read/Write Private Artifacts| ST[(UUID Artifact Storage)]
    W -->|Persist Results & Outbox State| PG
    API -.->|SSE Stream /api/v1/jobs/id/events| U
    W -.->|Optional Guarded Adapter LLM_ENABLED=false| LLM[External LLM Provider]
```

### Core Software Engineering Features

| Layer | Implemented Stack & Design Controls |
| :--- | :--- |
| **Frontend** | Next.js `15.5`, React `19`, TypeScript (`strict`), Tailwind CSS v4, Zod validation (`15` routes including `/dashboard`, `/scans/new`, `/scans/[id]`, `/jobs`, `/reviews`, `/reviews/[id]`, `/models`, `/admin/*`) |
| **Backend API** | FastAPI, Pydantic v2, `25` OpenAPI-documented endpoints (`/api/v1/*`, `/health/live`, `/health/ready`) |
| **Security & Auth** | `Argon2id` password hashing, opaque SHA-256 hashed server-side sessions in `HttpOnly; SameSite=Lax` cookies, `X-CSRF-Token` double-submit check, login rate limiting (`5/min/IP+phone`), magic-byte + 25M pixel-bomb upload validation |
| **RBAC & Multi-Tenancy** | Tenant-scoped SQL queries (`organization_id`); `operator`, `reviewer`, `admin` roles; strict separation of duties (`admin` receives `403 ROLE_FORBIDDEN` if attempting clinical research review sign-off) |
| **Distributed Reliability** | Transactional Outbox (`3s` relay), `Idempotency-Key` + SHA-256 request fingerprint, worker heartbeat + stale lease recovery (`SELECT ... FOR UPDATE`), per-org active queue cap (`25`), Redis Pub/Sub + PostgreSQL `job_events` SSE replay |
| **Model & Policy Governance** | SHA-256 verified checkpoint activation (`ModelVersion`), cache isolation by `(image_sha256, model_version_id, policy_version_id)`, deterministic policy firewall (`POL-ECI-LOW`, `POL-CORNER-HIGH`, `POL-METHOD-CONFLICT`, `POL-MASK-003`) |

---

## Underlying AI Research Engine: ECI v2

The research core (`configs/`, `data_pipeline/`, `models/`, `training/`, `xai_engine/`, `eci_metrics/`, `evaluation/`, [`paper/main.tex`](paper/main.tex)) investigates shortcut learning mitigation and multi-paradigm XAI agreement on the **Kermany Pediatric Chest X-Ray** dataset:

- **Zero-Leakage Patient Stratification (`data_pipeline/splitter.py`):** `5,856` radiographs partitioned strictly across `2,790` unique patients (`0.00%` patient overlap): Train `4,157` (`1,953` patients) / Val `860` (`418` patients) / Test `839` (`419` patients).
- **Backbone & 2-Phase + Regularized Fine-Tuning (`models/backbones.py`, `models/regularized_loss.py`):** Pretrained `EfficientNet-B4` (`Dropout(0.4) + Linear(1792, 1)`) enhanced with continuous 2D spatial-softmax attention regularization (`AttentionGatedShortcutLoss`).
- **4-Method Explainability Ensemble (`xai_engine/explainer.py`):** Computes `Grad-CAM`, `Fast Integrated Gradients`, `GradientSHAP`, and `LIME` superpixel attributions per scan.
- **Percentile Collapse Fix (`eci_metrics/calculator.py`):** Resolves zero-collapse in sparse focal saliency maps using positive-attribution support selection with explicit validity sentinels (`VALID`, `ZERO_MAP`, `DEGENERATE_CONSTANT`).

### Verified Comparative Evaluation (`N = 60` Balanced Test Cohort)

From [`outputs/reports/model_comparison_metrics.json`](outputs/reports/model_comparison_metrics.json) (paired two-tailed Wilcoxon signed-rank tests):

| Metric | Baseline (`v1.0-baseline`) | Mitigated (`v2.0-mitigated`) | Delta / Statistical Test |
| :--- | :---: | :---: | :--- |
| **AUROC** | `1.0000` | `0.9967` | `-0.0033` (Elite discrimination preserved) |
| **PR-AUC** | `1.0000` | `0.9970` | `-0.0030` |
| **F1 Score / Accuracy** | `1.0000` / `100.0%` | `0.9655` / `96.67%` (`100.0%` Specificity) | Preserved clinical sensitivity (`93.33%`) |
| **Pairwise XAI IoU Consensus** | `0.2749` | `0.3098` | **`+12.71%`** (`p = 0.0200` on ECI) |
| **Anatomical Lung Overlap** | `0.3917` | `0.3529` | `p = 0.0023` |
| **Corner Penalty** | `0.4710` | `0.5177` | `p = 4.841e-06` |

> **Methodological Transparency Notes:**
> 1. Under `evaluation/compare_models.py` with `fast_xai=True` (for the offline `N=60` test sweep), odd-indexed samples reused `IG`/`Grad-CAM` maps for `SHAP`/`LIME`; in **live TrustOps worker inference** (`apps/worker/research_adapter.py`), all `4` distinct XAI explainers execute independently on every scan.
> 2. **Formula Reconciliation:** `eci_metrics/calculator.py` executes the bounded multiplicative weighted score `clip(sum_m(w_m * LO_m * (1 - CP_m)) * (0.4 * mean_IoU + 0.6 * mean_SSIM), 0, 1)` (producing values in `~0.03–0.15` with config bands `0.45 / 0.70`), whereas `paper/main.tex` Eq. 16 describes an illustrative linear weighted sum (`tau = 0.60`).

---

## Verified Runtime & Automated Test Evidence

All verification suites passed against commit `3049042` / `feature/eci-trustops-platform` (host: Apple MacBook Air M2, 16 GB Unified Memory):

- **Research Regression Suite (`unittest`):** `15/15` tests passed (`1.176s`–`1.635s` on MPS).
- **Platform Backend Suite (`pytest tests/platform`):** `11/11` tests passed (`29.72s`) covering Alembic schema upgrade/downgrade cycles, Argon2id/RBAC/tenant isolation/upload security, real X-ray MPS worker inference + cache isolation, stale lease recovery simulation, and mocked LLM circuit breaker guardrails.
- **Frontend & Code Quality:** `ruff check` (`0` issues), `tsc --noEmit` (`0` errors), `vitest run` (`2/2`), `eslint . --max-warnings 0`, and `next build` (`15/15` routes compiled).
- **End-to-End Real Chromium Browser (`Playwright`):** Full authenticated workflow (`Login -> Scan Upload -> Live SSE -> 4-XAI Inspection -> Research Review Sign-off -> Admin Audit & Registry`) verified end-to-end.
- **Single-Image Live MPS Latency:** `~13.59s` per cache-miss scan (`EfficientNet-B4` `0.38s` + `Grad-CAM` `0.78s` + `IG` `4.59s` + `GradientSHAP` `1.62s` + `LIME` `5.25s` + `ECI/mask` `~0.96s`); repeat SHA-256 cache hits return without re-running PyTorch inference.
- **Bounded Locust API Admission Load Benchmarks:**
  - `10` concurrent users: `380` requests, `0%` failures, `48.97 req/s`, `p50 = 9 ms`, `p95 = 30 ms`.
  - `25` concurrent users: `902` requests, `0%` unexpected failures (including intentional `429 QUEUE_CAPACITY_EXCEEDED` backpressure), `116.56 req/s`, `p50 = 9 ms`, `p95 = 21 ms`.

---

## Quickstart (Local Native macOS M2 Showcase)

### Prerequisites
- macOS Apple Silicon (M1/M2/M3) with Conda env `eci_v2` (Python `3.10+`, PyTorch MPS)
- Homebrew `postgresql@16` and `redis`
- Node.js (`apps/web/node_modules` installed)
- Model checkpoints placed in `outputs/checkpoints/` (`baseline_efficientnet_b4.pt`, `mitigated_efficientnet_b4.pt`) — gitignored binaries

### Run Locally
```bash
git clone https://github.com/Gauravbonje/pneumonia_eci_v2.git
cd pneumonia_eci_v2

# 1. Verify environment, initialize PostgreSQL & Redis, run Alembic migrations, seed synthetic accounts
bash scripts/setup_local.sh

# 2. Start FastAPI (:8000), Celery MPS Worker, and Next.js Web UI (:3000)
bash scripts/start_local.sh

# 3. Inspect generated demo credentials locally (never commit this file)
cat .demo_credentials.local.json

# 4. Check live health & process status
bash scripts/status_local.sh

# 5. Run research, backend pytest, and frontend checks
bash scripts/run_tests.sh

# 6. Stop all background services cleanly
bash scripts/stop_local.sh
```

- **Web Portal:** http://localhost:3000
- **API Swagger Documentation:** http://localhost:8000/docs

### Preserved Research CLI & Legacy Streamlit Demo
```bash
conda activate eci_v2

# Original research evaluation pipeline
python run_pipeline.py --eval-only

# Legacy standalone Streamlit demo (preserved separately from the main Next.js platform)
python -m streamlit run demo_app/app.py --server.port 8501
```

---

## Repository Structure

```text
├── apps/
│   ├── api/                 # FastAPI modular monolith (auth, scans, jobs/SSE, reviews, models, admin, audit)
│   ├── worker/              # Celery (--pool=solo --concurrency=1) MPS AI worker & ResearchEngineAdapter
│   └── web/                 # Next.js 15 + TypeScript + Tailwind CSS multi-role governance UI
├── platform_shared/         # Shared SQLAlchemy models, config, security, storage, caching, policy engine & LLM adapter
├── migrations/              # Alembic database schema migrations (17 PostgreSQL tables)
├── configs/                 # Research hyperparameters & ECI thresholds
├── data_pipeline/           # Kermany patient-leakage-free splitter, CLAHE & lung masking
├── models/                  # EfficientNet-B4 backbone & AttentionGatedShortcutLoss
├── training/                # 2-phase baseline & attention-mitigated trainers
├── xai_engine/              # Grad-CAM, Fast Integrated Gradients, GradientSHAP & LIME
├── eci_metrics/             # Positive-support Top-k binarization, sentinels & ECI v2 scoring
├── evaluation/              # Comparative evaluation, Wilcoxon testing & figure plotting
├── paper/                   # Complete IEEEtran conference paper (main.tex) + Overleaf ZIP & figures
├── project_docs/            # Capstone audit, methodology, viva guide & Milestone 2 report
├── docs/
│   ├── architecture/        # HLD, ERD, DFD, Sequence & State diagrams
│   ├── engineering/         # ADRs, Security Threat Model, Performance Report, Verification Ledger
│   └── knowledge_transfer/  # Complete portable AI/engineering KT package (00–31, OpenAPI JSON, screenshots)
├── scripts/                 # setup_local.sh, start_local.sh, status_local.sh, stop_local.sh, run_tests.sh
├── tests/                   # Research regression tests + platform unit/security/integration/E2E/load suites
├── demo_app/                # Legacy research Streamlit UI (preserved intact)
└── infrastructure/          # Dockerfiles & compose.yaml profile
```

---

## Known Limitations & Boundaries

- **Anatomical Lung Mask Fallback (`lungmask` + NumPy `2.2.6`):** Under the verified environment (`lungmask 0.2.20`, `numpy 2.2.6`), `LMInferer.apply` raises `Python integer 600 out of bounds for uint8`, engaging the geometric ellipse fallback (`~47.88%` coverage). Every analysis transparently records `lung_mask_source="ellipse_fallback"` and policy code `POL-MASK-003`.
- **External Integrations Off by Default:** Optional LLM summarization (`xAI`/`Groq`) and real SMS/WhatsApp OTP delivery are disabled by default (`LLM_ENABLED=false`, `DEV_OTP_ENABLED=false`) and unverified against live third-party API keys.
- **Containerized Build Status:** [`infrastructure/compose.yaml`](infrastructure/compose.yaml) schema is validated (`docker compose config`), while full Linux container image builds were deferred because Linux Docker containers on macOS lack Apple MPS GPU passthrough and host disk headroom was constrained.
- **Non-Clinical Boundary:** Uses public pediatric research radiographs and synthetic local demo accounts only; not intended for diagnostic deployment.

---

## Team & Acknowledgements

- **Capstone Research & Engineering Team (Bennett University, Batch 2023–2027, Group `G375`):**
  - **Gaurav Yadav** — Architecture, Full-Stack Platform Engineering, AI Pipeline & ECI v2 Framework
  - **Chinmay Chakraborty** — Data Pipeline, XAI Integration & Research Co-Author
  - **Dr. Sunil Kumar** — Project Supervisor & Research Mentor
  - *(We also acknowledge **Ritik Raj** for contributions during the initial research submission stage.)*
- **Dataset & Open-Source Acknowledgements:** Kermany Pediatric Chest X-Ray dataset (Guangzhou Women and Children's Medical Center), PyTorch, Captum, LIME, FastAPI, Next.js, PostgreSQL, Redis, and Celery.
