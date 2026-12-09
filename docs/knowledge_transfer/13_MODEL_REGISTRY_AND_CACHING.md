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
