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
