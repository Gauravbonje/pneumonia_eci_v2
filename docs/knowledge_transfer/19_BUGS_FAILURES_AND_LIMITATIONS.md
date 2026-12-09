# 19 — Bug History, Failure Register & Unresolved Limitations

## 1. Engineering Failure Register (Historical & Resolved)

| ID | Component | Symptom / Error Message | Root Cause | Resolution & Evidence | Status |
|---|---|---|---|---|---|
| **BUG-01** | `src/eci_v2.py` | Sparse lesions yielded 100% full-image top-k masks | `np.percentile(hmap, 80) == 0.0` caused `hmap >= 0.0` to select all zero background pixels | Fixed in `eci_metrics/calculator.py` positive-support fallback (`threshold <= 0 -> hmap > 0`) + sentinel states; verified in `test_smoke.py` & `test_pipeline_integration.py` | **RESOLVED** |
| **BUG-02** | Legacy split | Potential patient overlap across splits | Directory splits didn't isolate multi-exposure patient IDs | Built `data_pipeline/splitter.py` (`2,790` patients, `0%` overlap verified in `split_manifest.json`) | **RESOLVED** |
| **BUG-03** | `apps/worker` (`celery`) | `VersionMismatch: Redis transport requires redis-py versions 6.1.0 or later. You have 5.3.1` | Celery `5.7.0`/Kombu incompatible with `redis 5.3.1` | Upgraded `eci_v2` & `Dockerfile.{api,worker}` to `redis>=6.1,<7.0`; verified live worker startup | **RESOLVED** |
| **BUG-04** | `scripts/start_local.sh` | `Could not find a production build in the '.next' directory` | `next start` invoked from repo root instead of `apps/web` | Passed `"$ROOT_DIR/apps/web"` dir argument + `</dev/null`; verified `web: RUNNING` | **RESOLVED** |
| **BUG-05** | `apps/web/eslint.config.mjs` | `5,654` ESLint problems after `next build` | ESLint 9 scanned generated `.next/types/` & `next-env.d.ts` | Added `ignores: [".next/**", "node_modules/**", "next-env.d.ts"]`; verified `0` warnings | **RESOLVED** |
| **BUG-06** | Redis CLI dump | `dump.rdb` dropped in repo root | `redis-server --daemonize yes` defaulted working dir | Added `--dir /opt/homebrew/var/db/redis` to scripts and `dump.rdb` to `.gitignore` | **RESOLVED** |
| **BUG-07** | `data_pipeline/preprocessing.py` (`lungmask`) | `RuntimeWarning: Python integer 600 out of bounds for uint8` | Upstream `lungmask==0.2.20` + `numpy==2.2.6` uint8 overflow inside `LMInferer.apply` | **Preserved research code**; worker surfaces `lung_mask_source="ellipse_fallback"` transparently | **UNRESOLVED UPSTREAM** |

## 2. Unresolved Limitations Classification

| Severity / Category | Limitation & Impact | Source / Evidence |
|---|---|---|
| **Critical / Research** | **Geometric Ellipse Mask Fallback Active:** All evaluated ECI Lung Overlap (`LO`) figures in current TrustOps runs reflect the center geometric ellipse (`~47.88%` coverage), NOT validated anatomical R231 segmentation, until `lungmask`/NumPy compatibility is repaired. | `data_pipeline/preprocessing.py:72-80`, `.system_generated/tasks/task-1264.log` |
| **High / Research** | **ECI Formula & Threshold Divergence:** `eci_metrics/calculator.py` implements multiplicative weighted ECI (`~0.03–0.15`), while `paper/main.tex` presents a linear formula (`tau=0.60`), and `configs/base_config.py` locks `0.45`/`0.70`, yielding `100%` `REVIEW_REQUIRED` flagging in conservative mode. | `eci_metrics/calculator.py:381-425`, `paper/main.tex:329-343` |
| **High / Research** | **Mitigated Model `N=60` Corner Penalty:** On `N=60` test sample, `mitigated` raised mean IoU (`+12.71%`) cleanly, but `corner_penalty` was `0.5177` vs baseline `0.4710` (`p=4.84e-06`), and `compare_models.py` used odd-index `fast_xai` copying approximations. | `outputs/reports/model_comparison_metrics.json`, `evaluation/compare_models.py:105-109` |
| **Medium / Ops** | **Host SSD Constraint & Deferred Container Builds:** Only `11.20 GiB` free disk; `Dockerfile.{api,worker,web}` builds untested locally; Linux Docker lacks Apple MPS. | `docs/engineering/STORAGE_LEDGER.md` |
| **Medium / Security** | **Local HTTP Development Mode:** `COOKIE_SECURE=false`; `npm audit` offline; no real SMS/WhatsApp OTP or HTTPS TLS termination active; **not clinically or HIPAA/GDPR certified**. | `.env.example`, `docs/engineering/VERIFICATION_LEDGER.md` |
| **Low / Integration** | **External LLM Key Pending:** Optional LLM adapter verified solely via deterministic fallback & mocked responses (`LLM_ENABLED=false`). | `platform_shared/llm_adapter.py` |
