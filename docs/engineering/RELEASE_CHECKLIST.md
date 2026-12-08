# ECI TrustOps — Release Acceptance Checklist

- [x] Auth: valid and invalid login (`test_unauthenticated_and_invalid_login_rejected`, Playwright E2E)
- [x] Auth: brute-force rate limit (`5/min/IP+phone` verified in Locust Run A & `rate_limit.py`)
- [x] Auth: expired and revoked sessions (`test_rbac_upload_csrf_idempotency_and_cross_tenant_isolation`)
- [x] AuthZ: operator cannot submit review or activate model (`403`)
- [x] AuthZ: admin cannot submit clinical review (separation of duties `403`)
- [x] AuthZ: cross-organization scan/job/artifact/SSE access denied (`404`)
- [x] File Security: corrupted image, spoofed extension, oversized/unsafe filename rejected
- [x] Async: duplicate `Idempotency-Key` replay & payload mismatch `409`
- [x] Async: stale worker lease crash recovery (`recover_stale_jobs` -> `RETRY_WAIT` + outbox)
- [x] Async: transactional outbox durable dispatch (`OutboxEvent` + background relay)
- [x] AI Engine: checkpoint SHA-256 verified + `weights_only=True` MPS inference + 4 XAI + ECI
- [x] Policy: deterministic evaluation of low ECI, corner penalty, invalid/missing XAI
- [x] LLM: disabled fallback, timeout/rate-limit circuit breaker, invalid JSON & hallucinated metric rejected
- [x] Frontend & E2E: full Chromium Playwright login -> upload -> SSE -> XAI -> review -> admin audit passed
- [x] Load & Ops: bounded 10u/25u Locust benchmarks measured; `setup_local`/`start_local`/`stop_local`/`run_tests` verified
- [~] Containerization: `Dockerfile.*` & `compose.yaml` validated; full multi-GB image build deferred to preserve host SSD headroom
- [ ] Optional Live LLM Key: deferred until user optionally enables `.env` `LLM_API_KEY`
