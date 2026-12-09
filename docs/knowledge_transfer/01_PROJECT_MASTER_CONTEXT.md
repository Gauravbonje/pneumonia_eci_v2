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
