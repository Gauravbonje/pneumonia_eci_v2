# ECI TrustOps — Explainable AI Governance & Human-in-the-Loop Medical Imaging Platform

> **Course:** CSET400C | **Group:** G375 | **Institution:** Bennett University, Greater Noida  
> **Research Notice:** ECI TrustOps is an academic research governance prototype built around the ECI v2 research engine. It is **not** a clinically validated medical device and must not be used for medical diagnosis or treatment decisions.

---

## 1. Platform Overview

ECI TrustOps transforms the **Explanation Consensus Index v2 (ECI v2)** chest radiograph research engine (`EfficientNet-B4` + `Grad-CAM` + `Integrated Gradients` + `GradientSHAP` + `LIME` + `U-Net/Fallback Lung Mask`) into a multi-tenant, asynchronous, auditable software platform:

- **Frontend (`apps/web`):** Next.js 15 + TypeScript + Tailwind CSS role-based workspace (`/login`, `/dashboard`, `/scans/new`, `/scans/[id]`, `/jobs`, `/reviews/[id]`, `/models`, `/admin/*`).
- **Backend API (`apps/api`):** FastAPI modular monolith with PostgreSQL 16 + Alembic migrations, opaque server-side `HttpOnly` cookie sessions + CSRF protection, Argon2id password hashing, RBAC (`operator`, `reviewer`, `admin`), tenant isolation, private UUID artifact storage, Transactional Outbox, Idempotency keys, Model Registry, version-isolated SHA-256 caching, SSE (`Last-Event-ID` replay), and optional LLM adapter with circuit breaker + deterministic fallback.
- **AI Worker (`apps/worker`):** Native macOS Apple Silicon MPS Celery worker (`--pool=solo --concurrency=1`) backed by Redis with heartbeat + stale-lease crash recovery.
- **Legacy Research Demo (`demo_app/app.py`):** Preserved intact as the standalone Streamlit research demo.

---

## 2. Quickstart (Native macOS M2 Showcase — Profile A)

```bash
cd "/Users/gauravyadav/Desktop/CAPSTONE PROJECT"

# 1. Verify environment, initialize PostgreSQL/Redis, run Alembic migrations & seed demo accounts
bash scripts/setup_local.sh

# 2. Start API (:8000), native MPS Worker, and Next.js Web UI (:3000)
bash scripts/start_local.sh

# 3. Check process status and dependency readiness
bash scripts/status_local.sh

# 4. Run full automated verification suite
bash scripts/run_tests.sh

# 5. Stop managed processes cleanly
bash scripts/stop_local.sh
```

- **Web Portal:** `http://localhost:3000`
- **API Docs (Swagger):** `http://localhost:8000/docs`
- **Demo Credentials:** Generated locally in `.demo_credentials.local.json` (`chmod 600`, gitignored).

---

## 3. Engineering Documentation

- [Architecture, ERD, DFD, Sequence & State Diagrams](docs/architecture/ECI_TRUSTOPS_ARCHITECTURE.md)
- [Architecture Decision Records (ADRs)](docs/engineering/ARCHITECTURE_DECISIONS.md)
- [Security Threat Model](docs/engineering/SECURITY_THREAT_MODEL.md)
- [Measured Performance & Load Report](docs/engineering/PERFORMANCE_REPORT.md)
- [Showcase Script & Viva Guide](docs/engineering/SHOWCASE_AND_VIVA_GUIDE.md)
- [Verification Ledger](docs/engineering/VERIFICATION_LEDGER.md)

---

## 4. Preserved Research Engine & Original CLI

Original research modules remain the single source of truth (`configs/`, `data_pipeline/`, `models/`, `training/`, `xai_engine/`, `eci_metrics/`, `evaluation/`, `paper/`):

```bash
conda activate eci_v2
python run_pipeline.py --eval-only
```

- **Verified Checkpoints (`outputs/checkpoints/`):** `baseline_efficientnet_b4.pt` (`v1.0-baseline`) and `mitigated_efficientnet_b4.pt` (`v2.0-mitigated`).
- **Dataset:** Kermany Pediatric Chest X-Ray cohort (`data/raw/chest_xray/`, 5,856 images, 0% patient leakage manifest).
