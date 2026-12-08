# ECI TrustOps — Phase 0 Report (Repository & Environment Audit)

**Status:** GATE 0 PASSED  
**Date:** 2026-12-09  

## Audit Scope
- Verified repository structure, git status, `.gitignore`, research modules, checkpoints, public datasets, disk space, and system services.
- Executed existing research regression suite (`tests/test_smoke.py`, `tests/test_pipeline_integration.py`).
- Executed actual MPS single-image end-to-end smoke test on `data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg` with `mitigated_efficientnet_b4.pt`.

## Verification Summary
| Check | Command | Outcome | Status |
|---|---|---|---|
| Research regression tests | `python -m unittest discover -s tests -v` (in `eci_v2`) | `15` tests ran in `1.635s`, `0` failures, `OK` | VERIFIED |
| Checkpoint `weights_only=True` & SHA-256 | `scratch/phase0_smoke.py` | All 4 `.pt` files verified (`706` keys) | VERIFIED |
| End-to-end MPS inference + 4 XAI + ECI | `scratch/phase0_smoke.py` | `13.59s` total on `mps`; all 4 XAI `VALID`; `eci=0.0333`, `flagged=True` | VERIFIED |
| PostgreSQL 16 status | `/opt/homebrew/opt/postgresql@16/bin/pg_isready` + `psql -lqt` | Running on `:5432`; `eci_trustops` does not exist yet | VERIFIED |
| Redis binary & port check | `lsof -i :6379` | Port `6379` free; `redis-server` installed | VERIFIED |
| Node / npm / Docker | `node -v`, `npm -v`, `docker --version` | Node `v25.6.1`, npm `11.9.0`, Docker `29.2.1` | VERIFIED |

## Observed Limitations & Decisions
1. `lungmask` R231 raised `Python integer 600 out of bounds for uint8` with NumPy `2.2.6`, triggering geometric ellipse fallback (`0.4788` lung area coverage). The Research Engine Adapter will capture and surface `lung_mask_source` (`r231` vs `ellipse_fallback`) explicitly rather than hiding fallback behavior.
2. Disk has `12 GiB` free (`>= 8 GiB` required). We will reuse `eci_v2` Conda environment for API + Worker instead of creating a duplicate PyTorch virtualenv, and run PostgreSQL/Redis natively via Homebrew for local showcase.
3. `ECI_LOW_THRESHOLD=0.45` (`base_config.py`) vs `tau=0.60` (`paper/main.tex`) is documented and modeled via `policy_versions` without silently changing `eci_metrics/calculator.py`.
