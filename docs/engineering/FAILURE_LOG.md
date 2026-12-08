# ECI TrustOps — Failure Log

| ID | Timestamp | Component | Symptom | Root Cause | Resolution | Status |
|---|---|---|---|---|---|---|
| F-001 | 2026-12-09 | `data_pipeline/preprocessing.py` (`lungmask` R231) | `RuntimeWarning: Python integer 600 out of bounds for uint8` | Upstream `lungmask` / `numpy 2.2.6` uint8 cast overflow | Preserved upstream code; ellipse fallback engaged cleanly (`0.4788` mask coverage); surfaced `lung_mask_source` explicitly in engine adapter | DOCUMENTED |
