# Phase 1 Completion Report: Research Methodology Freeze

**Date:** November 2026  
**Status:** Completed & Approved  

---

## 1. Executive Summary
Phase 1 formalizes the scientific foundation of the ECI v2 Capstone Project. All research questions, mathematical equations, attribution algorithms, differentiable attention-gated loss functions, and patient-level splitting rules have been formally specified and frozen in `project_docs/RESEARCH_METHODOLOGY.md`.

## 2. Methodology Key Highlights
1. **Mathematical ECI v2 Formulation:**
   - 4 complementary explanation paradigms: Grad-CAM, Fast-IG, GradientSHAP, LIME.
   - Exact pairwise Jaccard consensus $\bar{J}$ over 6 method pairs.
   - Positive-support saliency thresholding solving percentile collapse.
   - Bounded composite index: $\text{ECI}_{v2} = 0.5 \bar{J} + 0.3 \bar{\text{LO}} - 0.2 \bar{\text{CP}}$.
2. **Differentiable Attention-Gated Shortcut Mitigation:**
   - Softmax spatial attention $A_{\text{spatial}}$ over EfficientNet-B4 final convolutional activations.
   - Continuous corner penalty $\mathcal{L}_{\text{corner}}$ and out-of-lung penalty $\mathcal{L}_{\text{out\_of\_lung}}$.
   - $C^1$ smooth analytical gradients enabling direct PyTorch backpropagation.
3. **Patient-Stratified Leakage-Free Splitting:**
   - Regex-based patient identification from Kermany file headers.
   - 70/15/15 disjoint patient-cohort partitioning.
4. **Hardware & Compute Protocol:**
   - Pinned to Apple Silicon M2 PyTorch MPS backend.
   - Batch size 16, mixed-precision MPS compatibility, explicit image caching.

## 3. Gate 1 Sign-Off
Research methodology is locked. Advancing directly to Phase 2: Dataset Acquisition & Preprocessing Pipeline.
