# ECI TrustOps — Storage Ledger

Initial check timestamp: 2026-12-09T00:50:35+05:30

## Baseline Storage Measurement
- Volume: `/System/Volumes/Data`
- Total: `228 GiB` | Used: `190 GiB` (`94%`) | Available: `12 GiB`
- Safety floor: `>= 8 GiB` free at all times
- Development target budget: `<= 2.0 GiB` additional usage

## Existing Large Research Artifacts (Read-Only / Do Not Duplicate)
- `outputs/checkpoints/baseline_efficientnet_b4.pt`: `67.65 MiB`
- `outputs/checkpoints/best_head.pt`: `67.65 MiB`
- `outputs/checkpoints/best_model.pt`: `67.65 MiB`
- `outputs/checkpoints/mitigated_efficientnet_b4.pt`: `67.66 MiB`
- `data/raw/chest_xray`: Existing public Kermany CXR cohort (preserved untouched)

## Phase Additions Ledger
| Phase | Component | Estimated Disk Delta | Measured Free Space After | Notes |
|---|---|---|---|---|
| Phase 0 | Audit & baseline verification | ~0 MiB | 12 GiB | Reuses existing `eci_v2` conda env and existing checkpoints |
