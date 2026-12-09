# System Architecture & Technical Specification

**Project:** Explanation Consensus Index v2 (ECI v2)  
**Academic Year:** 2026 | Capstone Course: CSET400C | Group: G375  
**Institution:** Bennett University, Greater Noida  

---

## 1. High-Level Architectural Flowchart

```mermaid
flowchart TD
    subgraph Data Pipeline
        RAW[Raw Kermany CXR Images\n5,856 files] --> SPLIT[splitter.py\nPatient Regex Extraction]
        SPLIT --> MANIFEST[split_manifest.json\n0% Patient Leakage]
        MANIFEST --> LOADER[dataset.py\nChestXrayDataset]
        LOADER --> CLAHE[preprocessing.py\nCLAHE Contrast Enhancement]
        LOADER --> LUNG[preprocessing.py\nU-Net R231 Lung Mask]
    end

    subgraph Deep Learning Engine
        CLAHE --> MODEL[backbones.py\nEfficientNet-B4 + Head]
        MODEL --> LOGITS[Inference Logits\nP(Pneumonia)]
        MODEL --> FEATS[Feature Activation Hook\n_blocks-1._project_conv]
    end

    subgraph Explainable AI Engine
        MODEL --> GCAM[explainer.py\nGrad-CAM Engine]
        MODEL --> IG[explainer.py\nFast Integrated Gradients]
        MODEL --> SHAP[explainer.py\nGradientSHAP Engine]
        MODEL --> LIME[explainer.py\nLIME Superpixel Surrogate]
    end

    subgraph ECI v2 Consensus Engine
        GCAM & IG & SHAP & LIME --> POS[calculator.py\nPositive Attribution Support]
        POS --> IOU[calculator.py\nPairwise Jaccard Agreement J]
        POS & LUNG --> LO[calculator.py\nPulmonary Lung Overlap LO]
        POS --> CP[calculator.py\nCorner Shortcut Penalty CP]
        IOU & LO & CP --> ECI[calculator.py\nComposite ECI v2 Score]
        ECI --> TRIAGE[calculator.py\nClinical Governance Triage\nAutonomous vs Flagged]
    end

    subgraph Mitigated Training
        FEATS & LUNG --> ATTN_LOSS[regularized_loss.py\nContinuous Attention Softmax]
        LOGITS & ATTN_LOSS --> BACKPROP[trainer.py / mitigated_trainer.py\nBackprop Optimization]
        BACKPROP --> MODEL
    end
```

---

## 2. Tensor Dimension & Data Flow Specifications

| Pipeline Stage | Input Tensor / Data | Operation / Layer | Output Tensor / Data | Device |
|---|---|---|---|---|
| **Raw Ingestion** | Radiograph file path | PIL Image RGB conversion | NumPy `(H, W, 3)` uint8 | CPU |
| **Preprocessing** | NumPy `(H, W, 3)` uint8 | CLAHE contrast enhancement | NumPy `(H, W, 3)` uint8 | CPU |
| **Augmentation** | NumPy `(H, W, 3)` uint8 | Albumentations `Resize(380, 380)` + Norm | Torch `(3, 380, 380)` float32 | CPU $\to$ MPS |
| **Backbone Conv** | Torch `(B, 3, 380, 380)` | EfficientNet-B4 Stem + MBConv 1..7 | Torch `(B, 1792, 12, 12)` | MPS |
| **Feature Hook** | `_blocks[-1]._project_conv` | Forward activation capture | Torch `(B, 448, 12, 12)` | MPS |
| **Head Projection** | Torch `(B, 1792, 1, 1)` | `Dropout(0.4) + Linear(1792, 1)` | Torch `(B, 1)` float32 logits | MPS |
| **Grad-CAM Hook** | Torch `(B, 1)` score | Full backward gradient hook | Torch `(B, 448, 12, 12)` gradients | MPS |
| **Attribution Reshape** | Channel-weighted maps | ReLU + Bilinear Upsample | NumPy `(380, 380)` float32 | MPS $\to$ CPU |
| **Saliency Top-k** | Saliency map `(380, 380)` | Positive support thresholding | Binary mask `(380, 380)` $\{0, 1\}$ | CPU |
| **Lung Overlap** | Top-k mask $\cap$ Lung mask | Elementwise multiplication / sum | Float scalar in $[0.0, 1.0]$ | CPU |
| **Consensus IoU** | Binary mask pairs $(M_i, M_j)$ | Jaccard intersection / union | Float scalar in $[0.0, 1.0]$ | CPU |

---

## 3. Package Architecture & Responsibilities

```
.
├── configs/
│   ├── __init__.py
│   └── base_config.py          # Centralized hyperparameter dataclasses, paths, and MPS detection
├── data_pipeline/
│   ├── __init__.py
│   ├── dataset.py              # PyTorch Dataset for Kermany CXR with manifest support
│   ├── downloader.py           # Kaggle API ingestion & cleanup
│   ├── preprocessing.py        # CLAHE, resizing, ImageNet norm, and U-Net lung masks
│   └── splitter.py             # Patient regex extraction and 0%-leakage split manifest
├── models/
│   ├── __init__.py
│   ├── backbones.py            # EfficientNet-B4 with classifier head & layer hook points
│   └── regularized_loss.py     # Continuous differentiable attention-gated loss
├── training/
│   ├── __init__.py
│   ├── trainer.py              # Baseline two-phase training loop
│   └── mitigated_trainer.py    # Shortcut-suppressing regularized fine-tuning loop
├── xai_engine/
│   ├── __init__.py
│   └── explainer.py            # 4-method attribution engine (Grad-CAM, IG, SHAP, LIME)
├── eci_metrics/
│   ├── __init__.py
│   └── calculator.py           # Bounded ECI v2, Lung Overlap, Corner Penalty, and triage sentinels
├── evaluation/
│   ├── __init__.py
│   ├── evaluator.py            # Single-model evaluation pipeline & figure generator
│   ├── compare_models.py       # Comparative research study (Baseline vs Mitigated + Wilcoxon)
│   └── visualizer.py           # Clinical report generator and saliency overlays
├── demo_app/
│   └── app.py                  # Streamlit interactive research dashboard
├── tests/
│   ├── __init__.py
│   ├── test_smoke.py           # 9 unit tests
│   └── test_pipeline_integration.py # 6 integration & regression tests
└── project_docs/               # Complete engineering & research reports
```
