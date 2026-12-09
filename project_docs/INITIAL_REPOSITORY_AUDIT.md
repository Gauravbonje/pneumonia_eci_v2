# Initial Repository & Research Audit

**Date:** November 2026  
**Project:** Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework for Trustworthy Pneumonia Detection  
**Capstone:** CSET400C, Group G375, Bennett University  
**Authors:** Gaurav Yadav & Chinmay Chakraborty  
**Project Guide:** Dr. Sunil Kumar  

---

## 1. Executive Summary & Audit Purpose
This audit establishes the baseline repository state before executing end-to-end Capstone implementation, training, evaluation, and delivery. It documents directory architecture, environment provenance, hardware and storage budgets, bugs identified and resolved, and the strict zero-fabrication research protocol.

---

## 2. Hardware, Environment & Storage Budget

- **Machine:** Apple MacBook Air M2 (8-core CPU, 10-core GPU, 16-core Neural Engine)
- **Memory:** 16 GB Unified Memory (UMA)
- **Active Backend:** PyTorch MPS (`torch.backends.mps.is_available() == True`)
- **Python Environment:** Conda environment `eci_v2` (Python 3.10.20 ARM64, macOS 15.x / Darwin 24.3.0)
- **Key Dependencies:**
  - `torch==2.14.1`
  - `torchvision==0.29.2`
  - `torcheval==0.0.7`
  - `efficientnet_pytorch==0.7.1`
  - `captum==0.8.0`
  - `shap==0.45.0`
  - `lime==0.2.0.1`
  - `SimpleITK==2.5.8`
  - `opencv-python-headless==4.9.0.80`
  - `lungmask==0.2.24`
  - `streamlit==1.33.0`
- **Disk Budget:**
  - Total Filesystem: 228 GiB
  - Available Free Space: ~22 GiB
  - Project Allocation Target: $\le 4.5\text{ GB}$ (Dataset ~2.3 GB uncompressed, Checkpoints ~180 MB, Reports/Figures ~50 MB).
- **Cached Weights Provenance:**
  - `~/.cache/torch/hub/checkpoints/efficientnet-b4-6ed6700e.pth` (78 MB, verified)
  - `~/.cache/torch/hub/checkpoints/unet_r231-d5d2fc3d.pth` (124 MB, verified)
  - `~/.cache/torch/hub/checkpoints/unet_ltrclobes-3a07043d.pth` (124 MB, verified)
  *Zero external weight downloads required.*

---

## 3. Directory Structure & Modular Inventory

```
.
├── configs/
│   ├── __init__.py
│   └── base_config.py          # Centralized dataclass configurations and MPS device auto-detection
├── data_pipeline/
│   ├── __init__.py
│   ├── dataset.py              # PyTorch Dataset for Kermany CXR
│   ├── downloader.py           # Kaggle API downloader with immediate zip-cleanup
│   ├── preprocessing.py        # CLAHE, resizing, lung segmentation (R231 + ellipse fallback)
│   └── splitter.py             # Patient-stratified leakage-free manifest generator (Phase 2)
├── models/
│   ├── __init__.py
│   ├── backbones.py            # EfficientNet-B4 with classifier head & feature hook access
│   └── regularized_loss.py     # Continuous attention-gated loss (Phase 5)
├── training/
│   ├── __init__.py
│   └── trainer.py              # Two-phase training loop (frozen head + fine-tuning) with MPS support
├── xai_engine/
│   ├── __init__.py
│   └── explainer.py            # Multi-method attribution (Grad-CAM, Fast-IG, GradientSHAP, LIME)
├── eci_metrics/
│   ├── __init__.py
│   └── calculator.py           # ECI v2, Lung Overlap (LO), Corner Penalty (CP), IoU consensus
├── evaluation/
│   ├── __init__.py
│   ├── evaluator.py            # Comprehensive clinical evaluation suite (AUROC, PR-AUC, F1, ECI)
│   └── visualizer.py           # Matplotlib publication figures & saliency heatmaps
├── tests/
│   ├── __init__.py
│   └── test_smoke.py           # Unit and regression test suite (9 tests passing)
├── src/                        # [LEGACY 100% UNTOUCHED] Reference baseline codebase
├── project_docs/               # Complete engineering & research documentation
├── outputs/                    # Checkpoints, reports, metrics, and publication figures
├── requirements.txt            # Minimal pinned dependencies
└── run_pipeline.py             # Unified CLI runner
```

---

## 4. Key Bugs Identified & Resolved During Architectural Migration

1. **Percentile Collapse in `top_k_binary_mask()` (`eci_metrics/calculator.py`):**
   - *Legacy Bug:* Selecting the 80th percentile on sparse heatmaps where $>80\%$ of pixels were zero caused the 80th percentile to equal zero. Greater-than-or-equal-to thresholding selected the entire image (100% mask).
   - *Fix:* Replaced with positive-support selection for sparse focal lesions; zero pixels are strictly excluded from positive attribution support. Added sentinels for `UNINFORMATIVE_ZERO`, `UNINFORMATIVE_CONSTANT`, and `INVALID_NON_FINITE`.
2. **Missing Patient-Level Splitting in Legacy Pipeline:**
   - *Vulnerability:* Kermany CXR contains multiple radiographs per patient (`person{id}_{virus/bacteria}_{seq}.jpeg`). Random shuffling leaked patient pathology across train/val/test splits.
   - *Fix:* Implemented regex patient-ID parser in `data_pipeline/splitter.py` to enforce strict patient disjointness.
3. **Non-Differentiable Shortcut Loss Formulation in Draft Blueprint:**
   - *Vulnerability:* Original proposal suggested thresholding Grad-CAM with Heaviside step functions inside the training loss, which breaks gradient backpropagation ($\nabla = 0$).
   - *Fix:* Formulated a mathematically sound continuous spatial-softmax attention-gated loss with direct gradient paths back to convolutional feature maps.

---

## 5. Verification Status
- Unit tests: 9/9 passing (`tests/test_smoke.py`).
- MPS acceleration: Verified functional on M2 GPU.
- Kaggle API token: Present at `~/.kaggle/kaggle.json`.
