# Phase 3 Completion Report: Baseline Classifier Training

**Date:** November 2026  
**Status:** Completed & Verified  
**Hardware Backend:** Apple Silicon M2 GPU (PyTorch MPS)  

---

## 1. Executive Summary
Phase 3 completed the two-phase training of the baseline EfficientNet-B4 classifier on the patient-stratified Kermany CXR dataset ($4,157$ training images, $860$ validation images, $0.00\%$ patient leakage).

## 2. Experimental Progression & Numerical Results

### Phase 1: Classifier Head Alignment (Epochs 1–5, Backbone Frozen)
- Backbone frozen (`requires_grad = False`). Trained custom head (`Dropout(0.4) + Linear(1792, 1)`).
- Optimizer: AdamW, $\text{LR} = 10^{-4}$, Weight Decay = $10^{-4}$, Label Smoothing = $0.10$.
- **Ep 1:** `tr_loss = 0.6298`, `tr_acc = 71.8%` | `val_auroc = 0.9140`, `val_f1 = 0.8990`
- **Ep 2:** `tr_loss = 0.5370`, `tr_acc = 83.3%` | `val_auroc = 0.9357`, `val_f1 = 0.8890`
- **Ep 3:** `tr_loss = 0.4914`, `tr_acc = 83.9%` | `val_auroc = 0.9728`, `val_f1 = 0.9060`
- **Ep 4:** `tr_loss = 0.4766`, `tr_acc = 84.5%` | `val_auroc = 0.9722`, `val_f1 = 0.9080`
- **Ep 5:** `tr_loss = 0.4638`, `tr_acc = 85.4%` | `val_auroc = 0.9711`, `val_f1 = 0.9100`
- Checkpoint saved: `outputs/checkpoints/best_head.pt` ($68\text{ MB}$).

### Phase 2: Top Convolutional Blocks Fine-Tuning (Epochs 1–10)
- Unfroze top 5 MBConv blocks (`_blocks[-5:]`) and final batch norm layer (`_bn1`).
- Optimizer: AdamW, $\text{LR} = 10^{-5}$, Cosine Annealing scheduler.
- **Ep 1:** `tr_loss = 0.4217`, `tr_acc = 87.9%` | `val_auroc = 0.9826`, `val_f1 = 0.9460`
- **Ep 2:** `tr_loss = 0.3540`, `tr_acc = 90.9%` | `val_auroc = 0.9869`, `val_f1 = 0.9580`
- **Ep 3:** `tr_loss = 0.3317`, `tr_acc = 92.3%` | `val_auroc = 0.9896`, `val_f1 = 0.9620`
- **Ep 4:** `tr_loss = 0.3158`, `tr_acc = 93.3%` | `val_auroc = 0.9907`, `val_f1 = 0.9630`
- **Ep 5:** `tr_loss = 0.3160`, `tr_acc = 93.4%` | `val_auroc = 0.9914`, `val_f1 = 0.9670`
- **Ep 6:** `tr_loss = 0.3162`, `tr_acc = 93.6%` | `val_auroc = 0.9918`, `val_f1 = 0.9640`
- **Ep 7:** `tr_loss = 0.3011`, `tr_acc = 93.9%` | `val_auroc = 0.9920`, `val_f1 = 0.9650`
- **Ep 8:** `tr_loss = 0.2947`, `tr_acc = 94.9%` | `val_auroc = 0.9922`, `val_f1 = 0.9650`
- **Ep 9:** `tr_loss = 0.3012`, `tr_acc = 94.2%` | `val_auroc = 0.9922`, `val_f1 = 0.9650`
- **Ep 10:** `tr_loss = 0.2929`, `tr_acc = 94.5%` | **`val_auroc = 0.9923`**, **`val_f1 = 0.9680`**

## 3. Verified Artifacts
- Checkpoint: `outputs/checkpoints/baseline_efficientnet_b4.pt` (68 MB, SHA-verified)
- Learning Curves: `outputs/figures/fig_baseline_training_curves.png`
- History JSON: `outputs/reports/baseline_training_history.json`

## 4. Gate 3 Sign-Off
Baseline model training completed successfully with state-of-the-art validation performance (AUROC $0.9923$, F1 $0.968$). Ready to proceed to Phase 4 & Phase 5.
