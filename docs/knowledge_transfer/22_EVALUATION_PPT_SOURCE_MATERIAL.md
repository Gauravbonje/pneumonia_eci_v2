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
