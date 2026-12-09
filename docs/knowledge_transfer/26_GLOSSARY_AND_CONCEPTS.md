# 26 — Technical Glossary & Project Concepts

- **Argon2id:** Memory-hard password hashing algorithm used in `platform_shared/security.py` to resist GPU/ASIC brute-force cracking.
- **Attention-Gated Shortcut Loss (`AttentionGatedShortcutLoss`):** Differentiable training loss in `models/regularized_loss.py` applying 2D spatial softmax over final conv activations (`12x12`) to penalize corner and out-of-lung energy during fine-tuning.
- **BOLA (Broken Object-Level Authorization):** Security flaw where User A reads User B's resource by guessing its ID. Prevented by checking `organization_id == auth.organization.id` on every DB query.
- **Circuit Breaker:** State machine (`CLOSED -> OPEN -> HALF_OPEN`) in `platform_shared/llm_adapter.py` that stops calling an external LLM for 60s after 3 failures and serves deterministic fallback instantly.
- **CLAHE (Contrast Limited Adaptive Histogram Equalization):** Local contrast enhancement applied to chest X-rays (`data_pipeline/preprocessing.py`) before CNN inference.
- **ECI v2 (Explanation Consensus Index v2):** Quantitative metric (`eci_metrics/calculator.py`) combining 4-method spatial agreement (IoU + SSIM), pulmonary lung overlap (`LO`), and outer 10% border energy (`CP`). *Audits attribution consistency, NOT diagnostic truth.*
- **Geometric Ellipse Fallback:** Backup lung mask (`cv2.ellipse`) engaged in `data_pipeline/preprocessing.py` when `lungmask` R231 fails on NumPy `2.2.6`.
- **HttpOnly Cookie & CSRF Token:** Session cookie unreadable by JavaScript (blocks XSS token theft), paired with an in-memory `X-CSRF-Token` header on mutations.
- **Idempotency Key:** Client-supplied UUID header deduplicating repeated uploads (`409` on payload mismatch).
- **MPS (Metal Performance Shaders):** Apple Silicon GPU acceleration backend (`torch.device("mps")`) used natively by the worker (`--pool=solo --concurrency=1`).
- **Optimistic Concurrency Control:** Using `scan.review_version` (`expected_version`) during review submission to reject conflicting simultaneous edits (`409 Conflict`).
- **Percentile Collapse:** Bug discovered in legacy `src/eci_v2.py` where `np.percentile(..., 80) == 0.0` on sparse lesions flagged 100% of background pixels. Resolved via positive-support selection in `eci_metrics/calculator.py`.
- **Separation of Duties:** Security policy preventing `admin` accounts from submitting clinical `reviewer` decisions (`403 Forbidden`).
- **Shortcut Learning ("Clever Hans"):** Model exploiting hospital corner markers (`L`/`R`) or scanner borders instead of true thoracic pathology.
- **SSE (Server-Sent Events):** Unidirectional HTTP event stream (`text/event-stream`) delivering live job stage events with `Last-Event-ID` PostgreSQL replay.
- **Transactional Outbox:** Pattern storing `ProcessingJob` and `OutboxEvent` in one Postgres transaction so jobs are never lost if Redis is temporarily down.
