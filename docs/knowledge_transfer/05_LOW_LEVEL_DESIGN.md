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
