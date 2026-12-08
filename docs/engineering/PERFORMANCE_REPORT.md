# ECI TrustOps — Measured Performance & Load Test Report

**Host Hardware:** Apple MacBook Air M2 (ARM64), 16 GB Unified Memory, Apple MPS active.  
**Important Methodology Note:** API admission concurrency (`POST /api/v1/scans` returning `202 Accepted` + database/outbox persistence) is measured separately from synchronous single-worker AI inference (`--pool=solo --concurrency=1` on MPS).

## 1. Single-Image Research Engine Pipeline Runtime (Measured on MPS)
- **Test image:** `data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg`
- **Model:** `mitigated_efficientnet_b4.pt` (`67.66 MB`, SHA-256 verified)
- **Fast XAI mode (`ig=15`, `shap=4`, `lime=50`):** **`13.5862 s` total**
  - Preprocessing (`apply_clahe` + transforms): `0.0113 s`
  - EfficientNet-B4 inference: `0.3823 s`
  - Lung mask (`get_lung_mask` ellipse fallback under NumPy 2.2.6): `0.7802 s`
  - Grad-CAM: `0.7796 s`
  - Integrated Gradients (15 steps): `4.5923 s`
  - GradientSHAP (4 samples): `1.6159 s`
  - LIME (50 samples): `5.2492 s`
  - ECI v2 calculation: `0.1753 s`

## 2. Bounded Locust API Concurrency Benchmarks
### Run A: Unshared Logins (10 Users, 10s) — Brute-Force Rate Limit Verification
- `POST /api/v1/auth/login`: `10` requests, `7` returned `429 Too Many Requests` (`5/min/IP+phone` limiter active).
- Subsequent unauthenticated `GET /scans` & `GET /jobs` safely returned `401 Unauthorized`.

### Run B: Authenticated 10 Concurrent Users (8s, Shared Session)
- **Total Requests:** `380` | **Failures:** `0 (0.00%)` | **Throughput:** `48.97 req/s`
- **Aggregated Latency:** `p50 = 9 ms`, `p95 = 30 ms`, `max = 78 ms`
- `POST /api/v1/scans`: `26` requests, `p50 = 24 ms`, `p95 = 54 ms`
- `GET /api/v1/scans`: `118` requests, `p50 = 12 ms`, `p95 = 53 ms`
- `GET /api/v1/jobs`: `118` requests, `p50 = 9 ms`, `p95 = 18 ms`
- `GET /health/live`: `118` requests, `p50 = 2 ms`, `p95 = 14 ms`

### Run C: Authenticated 25 Concurrent Users (8s, Shared Session + Queue Backpressure)
- **Total Requests:** `902` | **Failures:** `0 (0.00%)` | **Throughput:** `116.56 req/s`
- **Aggregated Latency:** `p50 = 9 ms`, `p95 = 21 ms`, `max = 185 ms`
- `POST /api/v1/scans` (202 Accepted up to org limit `25`, then intentional `429 QUEUE_CAPACITY_EXCEEDED`): `71` requests, `p50 = 10 ms`, `p95 = 37 ms`
- `GET /api/v1/scans`: `277` requests, `p50 = 11 ms`, `p95 = 26 ms`
- `GET /api/v1/jobs`: `277` requests, `p50 = 9 ms`, `p95 = 23 ms`
- `GET /health/live`: `277` requests, `p50 = 2 ms`, `p95 = 8 ms`

## 3. Operational Limits
- On a single M2 16 GB laptop, AI worker concurrency is intentionally locked to `1` (`solo` pool) to avoid MPS unified memory contention (`~13.6s` per cache-miss radiograph).
- Version-isolated cache hits bypass model/XAI compute cleanly; horizontal AI throughput scales by adding stateless worker nodes connected to PostgreSQL, Redis, and shared S3-compatible artifact storage.
