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
