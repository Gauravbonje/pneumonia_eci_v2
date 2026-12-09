# Master Progress Ledger: ECI v2 Capstone

**Project:** Explanation Consensus Index v2 (ECI v2)  
**Academic Session:** 2026  
**Capstone ID:** CSET400C - Group G375  
**Team Members:** Gaurav Yadav & Chinmay Chakraborty  
**Supervisor:** Dr. Sunil Kumar  

| Phase | Phase Name | Status | Artifacts / Reports | Verification Gate |
|---|---|---|---|---|
| **Phase 0** | Complete Repository & Research Audit | **COMPLETED & VERIFIED** | `INITIAL_REPOSITORY_AUDIT.md`, `PHASE_00_REPORT.md` | Hardware, Conda env, PyTorch MPS, directory structure verified. |
| **Phase 1** | Research Methodology Freeze & Scientific Spec | **COMPLETED & VERIFIED** | `RESEARCH_METHODOLOGY.md`, `PHASE_01_REPORT.md` | Mathematical formulations, patient-split rules, and ECI v2 metrics locked. |
| **Phase 2** | Dataset Acquisition & Preprocessing Pipeline | **COMPLETED & VERIFIED** | `data_pipeline/splitter.py`, `split_manifest.json`, `PHASE_02_REPORT.md` | Ingested Kermany CXR, zero-leakage patient-split (0.00% leakage). |
| **Phase 3** | Baseline Classifier Training & Validation | **COMPLETED & VERIFIED** | `baseline_efficientnet_b4.pt`, `PHASE_03_REPORT.md` | 2-phase training converged (Peak Val AUROC: 0.9923, F1: 0.9680). |
| **Phase 4** | XAI Engine & ECI v2 Computation | **COMPLETED & VERIFIED** | `xai_engine/explainer.py`, pilot test verification, `PHASE_04_REPORT.md` | 4-method attribution ensemble (Grad-CAM, IG, SHAP, LIME), latency $<2.5\text{ s}$. |
| **Phase 5** | Differentiable Attention & Shortcut Mitigation | **COMPLETED & VERIFIED** | `regularized_loss.py`, `mitigated_efficientnet_b4.pt`, `PHASE_05_REPORT.md` | Backward pass gradient verification ($\partial\mathcal{L}/\partial F > 0$), corner loss $\to 0.0215$. |
| **Phase 6** | Full Experimental Evaluation & Analysis | **COMPLETED & VERIFIED** | `model_comparison_metrics.json`, `comparison_table.md`, `PHASE_06_REPORT.md` | Preserved AUROC (0.9967), +12.71% consensus gain, Wilcoxon $p < 0.05$, 4 publication figures. |
| **Phase 7** | Interactive Research Dashboard (Streamlit) | **COMPLETED & VERIFIED** | `demo_app/app.py`, Streamlit 1.65.0, `PHASE_07_REPORT.md` | Multi-panel XAI viewer, ECI governance card, clinical triage badge. |
| **Phase 8** | Comprehensive QA & Automated Test Suite | **COMPLETED & VERIFIED** | `tests/test_smoke.py`, `tests/test_pipeline_integration.py`, `PHASE_08_REPORT.md` | 15 / 15 automated unit and integration tests passing in $1.79\text{ s}$ (100% pass rate). |
| **Phase 9** | Documentation & Academic Submission Deliverables | **COMPLETED & VERIFIED** | `CAPSTONE_FINAL_REPORT.md`, `PRESENTATION_SLIDES_OUTLINE.md`, `PHASE_09_REPORT.md` | Complete university capstone submission package with viva defense guide. |
| **Phase 10** | Final Verification & Handover | **COMPLETED & VERIFIED** | `FINAL_HANDOVER.md`, SHA-256 hashes, `PHASE_10_REPORT.md` | Checkpoints cryptographically verified, storage footprint $1.5\text{ GB} \le 4.5\text{ GB}$. |
