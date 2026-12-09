# 09 — Authentication, Authorization, Multi-Tenancy & Security Controls

## 1. Implemented Authentication Architecture (Opaque Sessions, NOT JWT)
1. **Phone Normalization:** `normalize_phone()` (`platform_shared/security.py:29-42`) parses inputs via Google `phonenumbers` library (`default_region="IN"`) into strict E.164 (`+919000000101`).
2. **Password Hashing:** `Argon2id` via `argon2-cffi` (`time_cost=2, memory_cost=65536, parallelism=2, hash_len=32, salt_len=16`). Plaintext passwords are never stored, logged, or returned.
3. **Opaque Server-Side Sessions:** `_issue_session()` generates a 32-byte URL-safe random token (`secrets.token_urlsafe(32)`), stores **only its SHA-256 digest** (`token_hash`) in `auth_sessions`, and sets cookie `eci_session` with `HttpOnly=True`, `SameSite="lax"`, `Path="/"`, `Secure=settings.cookie_secure` (`false` for HTTP `localhost`, `true` in HTTPS production).
4. **CSRF Protection:** Each session binds a 24-byte `csrf_secret` returned in `/auth/login` and `/auth/me` JSON responses and validated in constant time (`hmac.compare_digest`) via `X-CSRF-Token` header on all `POST|PUT|PATCH|DELETE` mutations (`verify_csrf`).
5. **Rate Limiting:** Redis-backed window counter (`5` attempts per `60s` per `IP + E.164 phone`) returning HTTP `429` + `Retry-After` header, with automatic thread-safe in-memory fallback if Redis is down (`apps/api/app/core/rate_limit.py`).
6. **OTP Architecture:** `OtpProvider` protocol (`apps/api/app/auth/router.py:34-55`) defines `DevelopmentOtpProvider` (disabled unless `DEV_OTP_ENABLED=true` AND `APP_ENV=development`) and `DisabledWhatsAppOtpProvider` (raises `RuntimeError`). Real SMS/WhatsApp OTP delivery is **NOT** verified/active; phone ownership is marked `phone_verified=False` on seeded demo accounts.

## 2. RBAC & Separation of Duties Matrix
Enforced strictly in FastAPI `Depends(...)` guards (`apps/api/app/auth/router.py:122-145`):

| Permission / Endpoint | `operator` | `reviewer` | `admin` | Enforcement Source |
|---|---|---|---|---|
| Upload scans (`POST /scans`) | YES | YES | YES | `scans/router.py:57` |
| List own/org jobs (`GET /jobs`) | Own only | Org all | Org all | `jobs/router.py:55` |
| Inspect org scans & XAI (`GET /scans*`, `/artifacts*`) | YES (own org) | YES (own org) | YES (own org) | `scans/router.py:243-485` |
| Cancel / Retry jobs | YES | Retry only | YES | `jobs/router.py:95,147` |
| View Review Queue (`GET /reviews*`) | **403 Denied** | YES | YES | `reviews/router.py:36,91` |
| Submit Research Review (`POST /scans/{id}/reviews`) | **403 Denied** | **YES** | **403 Denied** | `reviews/router.py:122` |
| View Models & Policies (`GET /models`) | YES | YES | YES | `model_registry/router.py:32` |
| Activate Model (`POST /models/{id}/activate`) | **403 Denied** | **403 Denied** | **YES** | `model_registry/router.py:76` |
| Manage Users / Read Audit / Metrics (`GET /admin/*`) | **403 Denied** | **403 Denied** | **YES** | `admin/router.py:41,71,106,138` |

## 3. Multi-Tenant Isolation & Upload Security
- **Tenant Isolation:** `AuthContext.organization` is resolved from `auth_sessions.organization_id` (server-side DB lookup), never trusting client headers or URL params. Cross-tenant IDs return `404` (`SCAN_NOT_FOUND` / `JOB_NOT_FOUND` / `ARTIFACT_NOT_FOUND`), leaking zero existence signals (`tests/platform/security/test_auth_rbac_upload.py:155-161`).
- **Upload Validation (`platform_shared/storage.py:72-169`):**
  1. Reads bounded `max_upload_bytes + 1` (`15 MB` cap -> HTTP `413`).
  2. Checks raw header magic bytes (`\xff\xd8\xff` JPEG, `\x89PNG\r\n\x1a\n` PNG -> HTTP `415`).
  3. Sets `Image.MAX_IMAGE_PIXELS = 25_000_000` (decompression-bomb protection -> `413`), runs `Image.open().verify()` + full `.convert("RGB").load()` decode (`400` on corrupt images).
  4. Discards user filename for filesystem writes (`org_{org_id}/scans/{uuid}{ext}`), enforces `Path.resolve().is_relative_to(root)`, writes via `mkstemp` + `fsync` + `os.replace`.
  5. Artifacts served exclusively via `GET /api/v1/artifacts/{ref}` with `X-Content-Type-Options: nosniff`, never mounted as static files.

## 4. Security Testing Evidence & Unresolved Deployment Risks
- **Verified Tests:** `test_unauthenticated_and_invalid_login_rejected`, `test_rbac_upload_csrf_idempotency_and_cross_tenant_isolation`, `test_cache_key_isolation_and_security_helpers`, and Locust `429` login throttling check (`7/10` throttled).
- **Remaining Risks / Deployment Restrictions:** Local HTTP requires `COOKIE_SECURE=false`; `npm audit` could not query online advisory DB inside offline sandbox; PostgreSQL RLS is app-enforced rather than DB policy-enforced; **no formal HIPAA/GDPR/SOC2 certification or external penetration test performed.**
