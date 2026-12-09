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
