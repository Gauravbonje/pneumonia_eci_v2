# 23 — Viva, Technical Interview & Resume Knowledge Base

## 1. Core Viva & Interview Q&A (Grounded Strictly in Verified Implementation)

### Research, XAI & Limitations
- **Q1 (Beginner): What is Shortcut Learning and why doesn't high AUROC guarantee safety?**
  - *Answer:* CNNs can cheat using dataset artifacts (lead `"L"`/`"R"` markers, scanner borders) rather than lung lesions. On our test sample `person1_virus_7.jpeg`, `Mitigated EfficientNet-B4` predicted `PNEUMONIA (94.46%)`, yet `Corner Penalty = 0.3998` and `ECI = 0.0469` triggered `REVIEW_REQUIRED` (`POL-ECI-LOW`, `POL-CORNER-HIGH`). `[EVIDENCE: visual_evidence/05_analysis_workspace_gradcam.png]`
- **Q2 (Intermediate): What was the Percentile Collapse bug you solved?**
  - *Answer:* Legacy `src/eci_v2.py` used `np.percentile(hmap, 80)` directly. On sparse lesions (<20% pixels positive), the 80th percentile is `0.0`, so `hmap >= 0.0` flagged 100% of zero-background pixels. `eci_metrics/calculator.py` (`top_k_binary_mask`, lines 146–154) falls back to `hmap > 0.0` when `threshold <= 0.0` and tags invalid maps with `STATUS_UNINFORMATIVE_ZERO` / `STATUS_INVALID_NON_FINITE`.
- **Q3 (Advanced/Critical Examiner Trap): Your `AttentionGatedShortcutLoss` was designed to suppress corner focus, yet `model_comparison_metrics.json` shows `mean_corner_penalty` `0.5177` (mitigated) vs `0.4710` (baseline) on `N=60`. Why?**
  - *Honest Answer (Do Not Hide):* During the 3-epoch mitigated fine-tuning (`training/mitigated_trainer.py`), internal training `corner_loss` on the `12x12` feature map fell (`0.0257 -> 0.0215`) and test pairwise IoU consensus increased `+12.71%` (`0.2749 -> 0.3098`). However, outer 10% border energy measured by `compute_corner_penalty` across all 4 post-hoc XAI maps did **not** drop on `N=60`, `lung_mask` fell back to a geometric ellipse (`lungmask` + NumPy 2.2.6 uint8 bug), and `compare_models.py` used an odd-index XAI copy optimization in fast mode. We surface `lung_mask_source` and policy flags transparently rather than overclaiming shortcut elimination.

### Backend, Distributed Systems & Databases
- **Q4: Why Modular Monolith + Independent Celery Worker instead of Microservices?**
  - *Answer:* Separates fast non-blocking HTTP (`FastAPI`, median ~`9–12ms`) from heavy `13.6s` PyTorch MPS compute (`--pool=solo --concurrency=1`) without network hop/deployment overhead on a 16GB M2 host (`apps/api` vs `apps/worker`).
- **Q5: How do you guarantee a scan is never lost if Redis crashes right after upload?**
  - *Answer:* **Transactional Outbox** (`apps/api/app/scans/router.py:211-238`, `apps/api/app/jobs/outbox.py`). `Scan`, `ProcessingJob`, and `OutboxEvent` commit in one PostgreSQL ACID transaction. FastAPI's `_outbox_relay_loop` polls unpublished rows `FOR UPDATE SKIP LOCKED` every 3s with exponential backoff until Redis returns. Delivery is at-least-once; worker `uq_analysis_job` and `FOR UPDATE` job claims handle duplicate deliveries idempotently.
- **Q6: What happens if the Celery worker crashes mid-LIME?**
  - *Answer:* Worker sets `lease_expires_at = now + 180s`. `recover_stale_jobs()` (`apps/worker/tasks.py:107-157`) detects expired `PROCESSING` rows and transitions them to `RETRY_WAIT` (emitting a new `OutboxEvent` up to `max_attempts=3`) or `FAILED` (`WORKER_CRASH_RETRY_EXHAUSTED`). Verified via simulated expired lease in `test_worker_and_sse.py`.
- **Q7: How does SSE survive browser refresh or temporary disconnect?**
  - *Answer:* Every stage change commits an incremental `seq` row to `job_events` in PostgreSQL before publishing to Redis Pub/Sub `job_events:{job_id}` (`apps/api/app/jobs/router.py:194-318`). Reconnect sends `Last-Event-ID`, replaying missed Postgres rows immediately.
- **Q8: Why is your cache key 7 fields instead of just `image_sha256`?**
  - *Answer:* `build_analysis_cache_key` (`platform_shared/cache_keys.py`) hashes `(organization_id, image_sha256, model_checkpoint_sha256, preprocessing_version, xai_config_hash, eci_version, policy_version_id)` so Tenant B never reads Tenant A's cached data and activating `mitigated` vs `baseline` never returns stale heatmaps.

### Security, Frontend & Optional LLM
- **Q9: How are Sessions, CSRF, RBAC, and Multi-Tenancy enforced?**
  - *Answer:* Argon2id hashes passwords; login sets `HttpOnly`, `SameSite=Lax` `eci_session` cookie storing only SHA-256 hash in `auth_sessions`; mutations verify `X-CSRF-Token` (`hmac.compare_digest`); every query scopes `organization_id` from server session (returns `404` cross-tenant); Admins cannot submit clinical reviews (`403`, separation of duties).
- **Q10: How do you keep external LLMs safe and zero-cost?**
  - *Answer:* `LLM_ENABLED=false` default. When enabled, only 12 anonymized numeric/policy metrics (`LlmEvidenceInput`) leave the boundary — zero images, zero PII. `validate_llm_output_against_evidence` rejects forbidden medical terms and invented numbers (`±0.05` tolerance), backed by a 3-failure `CircuitBreaker` and deterministic template fallback.

## 2. Role-Specific Interview Pitches & Truthful Resume Bullets
- **Backend / SDE:** *"Architected a multi-tenant FastAPI + PostgreSQL 16 + Redis/Celery governance platform (`17` Alembic tables) implementing Transactional Outbox, SHA-256 Idempotency keys (`409` conflict), lease-based crash recovery, SSE event replay, and 7-factor version-isolated caching (`9ms` median API latency across `902` Locust burst requests at `0%` unexpected errors)."*
- **Full-Stack:** *"Built a 13-route Next.js 15 TypeScript + Tailwind SaaS workspace integrating `HttpOnly` cookie auth, CSRF headers, role-scoped RBAC dashboards, real-time SSE job stage tracking, interactive XAI opacity overlays, and optimistic-lock human review flows (verified end-to-end with Chromium Playwright)."*
- **AI / ML / MLOps:** *"Integrated an EfficientNet-B4 pediatric pneumonia pipeline with 4-method XAI (`Grad-CAM`, `IG`, `GradientSHAP`, `LIME`), positive-support consensus scoring (`ECI v2`), SHA-256 checkpoint-verified Model Registry, deterministic policy triage, and a circuit-broken LLM evidence adapter with numeric grounding checks."*
