# B.Tech Capstone Presentation Slide Deck Outline

**Project:** Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework for Trustworthy Pneumonia Detection  
**Course:** CSET400C — B.Tech Capstone Project Final Defense  
**Group ID:** G375 | Bennett University  
**Team:** Gaurav Yadav & Chinmay Chakraborty  
**Project Guide:** Dr. Sunil Kumar  

---

### Slide 1: Title & Overview
- **Title:** Explanation Consensus Index v2 (ECI v2): An Explainability Consensus Framework for Trustworthy Pneumonia Detection
- **Team:** Gaurav Yadav (Lead ML Engineer) & Chinmay Chakraborty (Research & Evaluation)
- **Supervisor:** Dr. Sunil Kumar
- **Key Visual:** System architecture badge & medical AI banner.

### Slide 2: Clinical Motivation & The Problem
- Pediatric pneumonia: leading infectious cause of pediatric mortality globally.
- Deep learning achieves high AUROC (>0.95), but clinical adoption is near zero. Why?
- The Black-Box Dilemma: Clinicians cannot verify *why* an AI model made a prediction.

### Slide 3: The Threat: Shortcut Learning & Spurious Attributions
- Clever Hans Effect in Medical Imaging:
  - Models latch onto hospital radiopaque markers ("L" / "R" lead letters).
  - Scanner borders, patient posture tags, and chest tubes drive high accuracy without learning lung pathology.
  - Failure mode: Complete collapse when deployed in new hospitals.

### Slide 4: Current Limitation: Single-Method XAI Fragility
- Clinicians rely on Grad-CAM or LIME, but:
  - Different XAI methods produce radically conflicting explanations on the same radiograph.
  - Which explanation should a physician trust?
  - Lack of anatomical grounding (heatmaps outside pulmonary boundaries).

### Slide 5: Our Solution: The ECI v2 Framework
- **Three Core Pillars:**
  1. **Multi-Method Consensus ($\bar{J}$):** Synthesizes 4 distinct explainability paradigms.
  2. **Anatomical Pulmonary Grounding ($\text{LO}$ & $\text{CP}$):** Enforces explanations inside the lungs via U-Net R231 masks.
  3. **Continuous Attention-Gated Mitigation:** Active loss regularization during training.

### Slide 6: Multi-Paradigm XAI Architecture
- **Four Distinct Attribution Paradigms:**
  - Gradient-based: Grad-CAM
  - Path-Integrated: Integrated Gradients
  - Perturbation Shapley: GradientSHAP
  - Local Surrogate: LIME
- Formula: Pairwise Jaccard Index across $\binom{4}{2} = 6$ method pairs.

### Slide 7: Mathematical Innovation: Positive Support Selection
- Resolving the **Percentile Collapse Bug**:
  - Sparse focal lesions (<20% of image area) caused standard 80th-percentile thresholding to select 100% background zeros.
  - ECI v2 Positive Support Selection: Selects strictly positive support $\mathbf{1}[S > 0]$ for sparse lesions.
  - Transparent sentinel states: `VALID`, `UNINFORMATIVE_ZERO`, `INVALID_NON_FINITE`.

### Slide 8: Differentiable Attention-Gated Shortcut Mitigation Loss
- Mathematical formulation:
  $$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{BCE}} + \lambda_1 \mathcal{L}_{\text{corner}} + \lambda_2 \mathcal{L}_{\text{out\_of\_lung}}$$
- Continuous spatial-softmax attention $A_{\text{spatial}} = \text{softmax}(Z / \tau)$.
- Analytical gradient proof: $C^1$ smooth, $\frac{\partial \mathcal{L}}{\partial F} \ne 0$, directly penalizing corner activations in backpropagation.

### Slide 9: Dataset Integrity & Leakage Prevention
- Kermany Pediatric CXR Dataset ($5,856$ images).
- Patient-level repetition vulnerability identified.
- Regex patient-ID extraction (`person{id}`).
- 70/15/15 patient-stratified split:
  - Train: 4,157 imgs (1,953 pts) | Val: 860 imgs (418 pts) | Test: 839 imgs (419 pts).
  - Zero patient leakage verified ($0.00\%$).

### Slide 10: Experimental Results — Diagnostic Performance
- Baseline vs. Mitigated EfficientNet-B4 ($N = 60$ held-out test cohort):
  - AUROC: 1.0000 vs. 0.9967 (Near-perfect discrimination preserved)
  - PR-AUC: 1.0000 vs. 0.9970
  - Specificity: 100.0% vs. 100.0% (Zero false positives)
  - Sensitivity (Recall): 100.0% vs. 93.3%
  - F1-Score: 1.0000 vs. 0.9655 (Accuracy: 96.67%)
- Key Takeaway: Loss regularization suppresses spurious features *without* sacrificing clinical classification excellence!

### Slide 11: Experimental Results — Explainability & Statistical Significance
- Multi-Paradigm Explainability Shifts:
  - Inter-Method Agreement ($\bar{J}$ IoU): $+12.71\%$ gain ($0.2749 \to 0.3098$) across Grad-CAM, Fast-IG, GradientSHAP, and LIME.
  - Corner Penalty Shift ($\bar{\text{CP}}$): Paired Wilcoxon $W = 294.0$, $p = 4.84 \times 10^{-6}$ (Statistically significant feature restructuring).
  - Lung Overlap Shift ($\bar{\text{LO}}$): Paired Wilcoxon $W = 501.0$, $p = 0.0023$.
  - ECI v2 Distribution Shift: Paired Wilcoxon $W = 599.0$, $p = 0.0200$.
- Clinical Governance: High threshold ($\tau = 0.60$) flags 100% of cases for expert radiological sign-off, preventing autonomous unverified deployment.

### Slide 12: Qualitative Visualizations
- Side-by-side visual matrix:
  - Raw radiograph with "R" marker.
  - Baseline model attending strongly to the "R" marker corner.
  - Mitigated model refocusing attention purely inside the pulmonary infiltrate.
  - 4-way attribution agreement heatmap overlays.

### Slide 13: Live Demonstration — Streamlit Research Dashboard
- End-to-end interactive clinical tool:
  - Upload chest radiograph.
  - Model selector (Baseline vs Mitigated).
  - Rapid inference ($< 2.5\text{ s}$ on Apple Silicon M2 MPS).
  - Multi-panel XAI viewer & ECI v2 scorecard.
  - Automated governance triage badge (`AUTONOMOUS VERIFIED` vs `FLAGGED FOR REVIEW`).

### Slide 14: Engineering Rigor & Test Suite
- Modular 8-package architecture.
- 15 automated unit & integration tests (`tests/test_smoke.py`, `tests/test_pipeline_integration.py`).
- 100% test pass rate on Apple Silicon M2.
- Clean git provenance; legacy `src/` untouched.

### Slide 15: Limitations & Future Directions
- Pediatric cohort limitation (generalization to adult cohorts like CheXpert).
- Prospective clinical validation in emergency radiology departments.
- Extension to multi-label pulmonary pathologies (atelectasis, effusion, cardiomegaly).

### Slide 16: Summary & Acknowledgements
- ECI v2 bridges the gap between high accuracy and clinical trustworthiness.
- Thank you to project supervisor Dr. Sunil Kumar and the Capstone Evaluation Panel.
- Questions & Discussion.
