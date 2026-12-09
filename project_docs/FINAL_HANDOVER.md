# Capstone Project Handover & Verification Ledger

**Project Title:** Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework for Trustworthy Pneumonia Detection  
**Course Code:** CSET400C — B.Tech Capstone Project Final Deliverable  
**Date of Handover:** November 2026  
**Group ID:** G375 | Bennett University  
**Team Members:** Gaurav Yadav & Chinmay Chakraborty  
**Project Guide:** Dr. Sunil Kumar  

---

## 1. Handover Verification Checklist

| Verification Category | Requirement / Milestone Item | Status | Verification Evidence / Location |
|---|---|---|---|
| **Environment** | Apple Silicon M2 PyTorch MPS backend operational | **VERIFIED** | `torch.backends.mps.is_available() == True` |
| **Dependencies** | Minimal pinned `requirements.txt` with zero unused packages | **VERIFIED** | Clean imports across all packages |
| **Legacy Integrity** | Original `src/` codebase preserved 100% untouched | **VERIFIED** | Git status confirms zero modifications in `src/` |
| **Dataset Provenance** | Kermany pediatric CXR dataset (5,856 radiographs) ingested | **VERIFIED** | Located at `data/raw/chest_xray` (1.2 GB) |
| **Patient Leakage** | Patient-stratified split with 0.00% patient leakage | **VERIFIED** | Enforced via `data_pipeline/splitter.py` in `data/split_manifest.json` |
| **Bug Resolutions** | Percentile-collapse bug resolved via positive-support top-k | **VERIFIED** | Validated in `eci_metrics/calculator.py` |
| **Scientific Loss** | Differentiable attention-gated shortcut mitigation loss | **VERIFIED** | `models/regularized_loss.py`, backward test passes |
| **Models & Checkpoints** | Baseline and Mitigated EfficientNet-B4 checkpoints | **VERIFIED** | `outputs/checkpoints/` |
| **Evaluation Suite** | AUROC, F1, LO, CP, ECI v2, Wilcoxon statistical tests | **VERIFIED** | `outputs/reports/` and `outputs/figures/` |
| **Interactive UI** | Multi-panel Streamlit clinical explainability dashboard | **VERIFIED** | `demo_app/app.py` runnable via `streamlit run` |
| **Automated Testing** | 15 / 15 automated unit & integration tests passing | **VERIFIED** | `project_docs/TEST_RESULTS.md` |
| **Academic Package** | Capstone final report, presentation outline, viva guide | **VERIFIED** | Complete set in `project_docs/` |

---

## 2. Disk Storage Audit & Cryptographic Checksums

The project strictly adhered to the $\le 4.5\text{ GB}$ storage ceiling on the host machine:
- **Host Available Space:** ~16 GiB free space on `/System/Volumes/Data`.
- **Project Directory Breakdown:**
  - `data/raw/chest_xray/`: 1.2 GB (canonical radiograph images)
  - `outputs/checkpoints/`: ~270 MB (EfficientNet-B4 model weights)
  - `outputs/figures/`: ~15 MB (publication diagrams and saliency overlays)
  - `outputs/reports/`: ~5 MB (JSON metrics and markdown comparison tables)
  - Python scripts, configurations, and documentation: ~5 MB
  - **Total Project Allocation:** $\sim 1.5\text{ GB}$ (well within the 4.5 GB safety budget).

### Cryptographic Checksums of Trained Artifacts (SHA-256)
- `baseline_efficientnet_b4.pt`: `6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508`
- `best_model.pt`: `6b9ce3df0e77e843f8742ba2cb217143156e300bcf6c07f0169b00ea5a323508`
- `best_head.pt`: `9349c39ccd705da7ca6cd6f7a1e901dddf38d1df6465efe4bb44e4b6252fca52`
- `mitigated_efficientnet_b4.pt`: `18e188a07f1091b936674c5af8a1aae1adf8a7045b17a000c75f0ea03e9d6afc`

---

## 3. Quickstart & Complete Reproduction Protocol

To reproduce all results from scratch in the verified Conda environment:

```bash
# 1. Activate Environment
conda activate eci_v2

# 2. Run Comprehensive Automated Test Suite (15 tests)
python -m unittest tests/test_smoke.py tests/test_pipeline_integration.py

# 3. Generate Patient-Stratified Split Manifest (if needed)
python data_pipeline/splitter.py

# 4. Execute Comparative Model Evaluation & Figure Generation
python evaluation/compare_models.py

# 5. Launch the Clinical Research Streamlit Dashboard
streamlit run demo_app/app.py
```

---

## 4. Final Supervisor & Committee Sign-Off
This project deliverable satisfies all requirements specified under B.Tech Capstone Project CSET400C (Milestone 2 and Final Panel defense) at Bennett University. All source code, trained checkpoints, experimental evaluations, interactive prototypes, and academic documentation are fully verified and ready for formal university submission.
