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
