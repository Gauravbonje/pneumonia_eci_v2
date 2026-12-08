# ECI TrustOps — Environment Report (Phase 0 Verified)

## Host Hardware & OS
- Machine: Apple MacBook Air M2 (ARM64)
- Unified Memory: 16 GB
- Disk: 228 GiB volume, 12 GiB free at Phase 0 start

## Verified Runtimes & Tools
- Conda environment Python: `/Users/gauravyadav/miniconda3/envs/eci_v2/bin/python`
- PyTorch: `2.14.1` with active `mps` (`torch.backends.mps.is_available() == True`)
- Node.js: `v25.6.1` (`/opt/homebrew/bin/node`)
- npm: `11.9.0` (`/opt/homebrew/bin/npm`)
- Docker: `29.2.1` (`/Applications/Docker.app/Contents/Resources/bin/docker`)
- PostgreSQL 16: Running on `localhost:5432` (`/tmp:5432 - accepting connections`)
  - Existing databases: `gauravyadav`, `interviewgpt_db`, `postgres`, `shakti_db` (`eci_trustops` does not collide)
- Redis: Binary installed at `/opt/homebrew/bin/redis-server`; port `6379` currently free (not yet running)
- Ports checked: `3000`, `8000`, `6379` are free; `5432` hosts PostgreSQL 16.

## Verified Checkpoints (Phase 0 Smoke Test)
All `.pt` checkpoints passed `torch.load(..., map_location='cpu', weights_only=True)` with `706` state_dict keys:
- `baseline_efficientnet_b4.pt` (`67.65 MB`, sha256: `6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508`)
- `best_head.pt` (`67.65 MB`, sha256: `9349c39ccd705da7ca6cd6f7a1e901dddf38d1df6465efe4bb44e4b6252fca52`)
- `best_model.pt` (`67.65 MB`, sha256: `6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508`) — identical hash to baseline
- `mitigated_efficientnet_b4.pt` (`67.66 MB`, sha256: `18e188a07f1091b936674c5af8a1aae1adf8a7045b17a000c75f0ea03e9d6afc`)

## Research Engine Live Smoke Test (`person100_bacteria_482.jpeg`, MPS)
- Total 4-method pipeline (`ig_steps=15`, `shap_bg=4`, `lime_samples=50`): `13.5862 s`
  - Preprocess (CLAHE + Val transforms): `0.0113 s`
  - EfficientNet-B4 inference: `0.3823 s` (`prob = 0.844361`)
  - Lung mask: `0.7802 s` (`LMInferer R231` threw `Python integer 600 out of bounds for uint8` under numpy 2.2.6; cleanly engaged geometric ellipse fallback, coverage `0.4788`)
  - Grad-CAM: `0.7796 s` (`VALID`)
  - Integrated Gradients (15 steps): `4.5923 s` (`VALID`)
  - GradientSHAP (4 samples): `1.6159 s` (`VALID`)
  - LIME (50 samples): `5.2492 s` (`VALID`)
  - ECI v2 calculation: `0.1753 s` (`eci_score = 0.033303`, `mean_iou = 0.159529`, `lung_overlap = 0.29362`, `corner_penalty = 0.494797`, `flagged = True`)

## Research Threshold Discrepancy Audit
1. `configs/base_config.py` defines `ECI_LOW_THRESHOLD = 0.45`, `ECI_HIGH_THRESHOLD = 0.70`, and `eci_metrics/calculator.py` computes `eci_score = sum(w * lo * (1 - cp)) * (0.4 * iou + 0.6 * ssim)`.
2. `paper/main.tex` describes a linear formulation `0.50 * J + 0.30 * LO - 0.20 * CP` and triage cutoff `tau = 0.60`.
3. Decision: Do NOT alter `eci_metrics/calculator.py` research math. Expose exact threshold meanings explicitly in `policy_versions` (`research_calculator_v2_default` vs `demo_calibrated_v1`) as a versioned policy decision.
