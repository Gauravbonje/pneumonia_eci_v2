# 17 — Performance & Benchmark Analysis

Source of Truth: `scratch/phase0_smoke.py`, `docs/engineering/PERFORMANCE_REPORT.md`, and Locust stdout outputs.

## 1. Per-Stage AI & XAI Latency (Measured Single Radiograph on Apple M2 MPS)
- **Image:** `data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg` | **Model:** `mitigated_efficientnet_b4.pt` | **Fast Mode (`ig=15, shap=4, lime=50`):** **`13.5862 s`** total:
  - Preprocessing (`apply_clahe` + resize/norm): `0.0113 s`
  - EfficientNet-B4 classification forward pass: `0.3823 s`
  - Lung mask (`get_lung_mask` -> ellipse fallback): `0.7802 s`
  - Grad-CAM: `0.7796 s`
  - Integrated Gradients (`15` steps): `4.5923 s`
  - GradientSHAP (`4` bg): `1.6159 s`
  - LIME (`50` samples): `5.2492 s`
  - ECI v2 computation: `0.1753 s`
- *Observation on Full Workflow Runtime:* Notice ECI + PNG blending + upload on `person1_virus_7.jpeg` (`1000x544`) in `05_analysis_workspace_gradcam.png` measured **`14,273 ms` (`14.27 s`)** on `mps`. The system does **not** run full 4-method XAI in `< 2.5s` — LIME (`~5s`) and IG (`~4.6s`) dominate total latency.

## 2. Locust Bounded Concurrency Benchmarks (FastAPI Admission Layer)
Tested via `tests/platform/load/locustfile.py` against live `:8000` + worker + Postgres + Redis. **CRITICAL INTERPRETATION:** FastAPI API concurrency (`202 Accepted` queue admission) is completely distinct from MPS AI worker throughput (which remains serialized at `concurrency=1`).

| Run | Duration | Users | Total Reqs | Failures | Throughput | Aggregated p50 | Aggregated p95 | Key Observation |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Run A** (Unshared Logins) | 10s | 10 | 226 | `101` (`44.69%`) | 27.57 req/s | 3 ms | 15 ms | `7/10` logins hit `429 Too Many Requests` (`5/min` brute-force protection worked); unauthenticated follow-ups got `401`. `POST /scans` (3 accepted) `0%` errors, median `26ms`. |
| **Run B** (Shared Auth Session) | 8s | 10 | 380 | **`0 (0.00%)`** | 48.97 req/s | 9 ms | 30 ms | `POST /scans`: 26 reqs, `p50=24ms`, `p95=54ms`. `GET /scans`: `p50=12ms`. |
| **Run C** (Shared Auth + Backpressure) | 8s | 25 | 902 | **`0 (0.00%)`** | 116.56 req/s | 9 ms | 21 ms | `POST /scans`: 71 reqs (`p50=10ms`, `p95=37ms`) where Locust `catch_response` explicitly treated **HTTP `429` queue-cap responses** (`MAX_ACTIVE_JOBS_PER_ORG=25`) as expected successful backpressure! |

- **Benchmark Limitations:** Short `8–10s` local burst runs on loopback `localhost`; does not benchmark sustained multi-hour saturation, network WAN jitter, or full 50-user simultaneous X-ray completion.
