# Capstone Viva Voce & Technical Defense Preparation Guide

**Project:** Explanation Consensus Index v2 (ECI v2)  
**Course Code:** CSET400C — B.Tech Capstone Project Final Defense  
**Group ID:** G375 | Bennett University  
**Team:** Gaurav Yadav & Chinmay Chakraborty  
**Project Guide:** Dr. Sunil Kumar  

This comprehensive guide prepares the team for in-depth technical, scientific, clinical, and architectural questions from the Capstone Evaluation Committee.

---

## Category 1: Deep Learning & Computer Vision Foundations

### Q1: Why choose EfficientNet-B4 over standard architectures like ResNet-50, DenseNet-121, or Vision Transformers (ViT)?
**Answer:**
EfficientNet-B4 utilizes **Compound Scaling**, which uniformly scales network depth, width, and input resolution using a fixed compound coefficient $\phi$ ($\text{depth} = \alpha^\phi, \text{width} = \beta^\phi, \text{resolution} = \gamma^\phi$, where $\alpha \cdot \beta^2 \cdot \gamma^2 \approx 2$).
For medical radiography:
1. Input resolution $380 \times 380$ preserves subtle alveolar and interstitial opacities that are blurred out at $224 \times 224$ (ResNet/DenseNet default).
2. MBConv (Mobile Inverted Bottleneck Convolution) with depthwise separable convolutions and Squeeze-and-Excitation (SE) attention achieves 17.6M parameters—offering higher capacity than ResNet-50 with significantly fewer parameters and FLOPs than ViT-B/16.
3. On resource-constrained edge hardware (Apple Silicon M2, 16 GB UMA), EfficientNet-B4 provides an optimal Pareto frontier between diagnostic AUROC ($>0.96$) and inference latency ($<15\text{ ms}$ forward pass).

### Q2: What is the purpose of Squeeze-and-Excitation (SE) blocks in EfficientNet?
**Answer:**
SE blocks perform channel-wise feature recalibration. They explicitly model interdependencies between convolutional channels:
1. **Squeeze:** Global average pooling compresses spatial dimensions $(H, W)$ into a $1 \times 1 \times C$ channel descriptor.
2. **Excite:** A two-layer bottleneck MLP with ReLU and Sigmoid activation computes a per-channel modulation weight vector $s \in [0, 1]^C$.
3. **Scale:** Feature maps are multiplied channel-wise by $s$. This allows the model to selectively emphasize pathology-sensitive feature maps while suppressing irrelevant channels.

### Q3: Explain the two-phase training strategy and why it is essential for transfer learning in radiology.
**Answer:**
1. **Phase 1 (Classifier Head Training):** The pre-trained ImageNet backbone is completely frozen (`requires_grad = False`). Only the custom classification head (`Dropout(0.4) + Linear(1792 -> 1)`) is optimized with a higher learning rate ($\text{LR} = 10^{-4}$). This aligns the randomly initialized classification weights without corrupting the robust low-level edge and texture representations learned by the backbone.
2. **Phase 2 (Fine-Tuning Top Blocks):** The top 5 MBConv convolutional blocks and final batch normalization layers are unfrozen and fine-tuned with a lower learning rate ($\text{LR} = 10^{-5}$) using Cosine Annealing. This allows higher-level feature detectors to adapt to specific radiographic patterns (consolidation, air bronchograms) while preventing catastrophic forgetting.

### Q4: Why use Label Smoothing in medical image classification?
**Answer:**
Chest radiographs frequently exhibit noisy, ambiguous, or subjective labels due to inter-radiologist variability. Standard Binary Cross-Entropy with hard targets ($y \in \{0, 1\}$) forces logits towards $\pm \infty$, leading to overconfident predictions and poor calibration. Label smoothing replaces hard targets with soft targets:
$$y_{\text{smooth}} = y (1 - \alpha) + 0.5 \alpha$$
With $\alpha = 0.10$, a positive target becomes $0.90$ and negative becomes $0.10$. This regularizes logit magnitude, prevents overconfidence, and improves post-sigmoid probability calibration.

---

## Category 2: Explainable AI (XAI) & ECI v2 Formulations

### Q5: What is the fundamental difference between the four XAI methods in your ensemble?
**Answer:**
- **Grad-CAM:** Semi-parametric, gradient-weighted class activation mapping. Fast ($\sim 5\text{ ms}$), hooks into convolutional feature maps, but produces coarse, low-resolution saliency maps bound by the final feature grid.
- **Integrated Gradients (IG):** Axiomatically grounded path-integral attribution. Integrates gradients along the linear path from a black baseline to the input image. Satisfies *Completeness* ($\sum \text{attr} = F(x) - F(x_0)$) and *Sensitivity*, providing pixel-level resolution.
- **GradientSHAP:** Game-theoretic attribution. Computes expected gradients across multiple Gaussian-perturbed reference baselines to approximate Shapley values, providing robust variance reduction.
- **LIME:** Model-agnostic perturbation surrogate. Segments the image into superpixels (SLIC) and fits an interpretable linear regression model on perturbed binary neighborhood samples. Independent of model gradients.

### Q6: Why do individual XAI methods often produce conflicting heatmaps on the same image?
**Answer:**
Different XAI algorithms operationalize "importance" under completely different mathematical definitions:
- Grad-CAM measures convolutional channel activation magnitude weighted by gradient magnitude.
- Integrated Gradients measures accumulated directional derivatives along a specific interpolation path.
- LIME measures local decision surface linearity under random input masking.
If a network decision is influenced by multiple features or non-linear interactions, gradient methods may identify high local slope while perturbation methods identify global necessity. ECI v2 reconciles these perspectives by computing spatial consensus.

### Q7: Explain the "Percentile Collapse" bug and how your Positive Support Selection fixes it.
**Answer:**
In standard saliency binarization, researchers select the top-$k$ salient region by computing the $(1-k)$ percentile (e.g., 80th percentile for $k=0.20$) and thresholding $M = \mathbf{1}[S \ge \tau_{0.80}]$.
However, in medical radiographs, focal lesions (e.g., small lobar consolidation) often occupy only $3\%\text{--}5\%$ of the image area, leaving $>80\%$ of pixels exactly zero.
Consequently, the 80th percentile evaluates to $0.0$. Evaluating $S \ge 0.0$ selects every background pixel, causing the mask to balloon to $100\%$ of the image!
**Our Fix (Positive Support Selection):**
We explicitly count the positive attribution support $|\mathcal{P}| = \sum \mathbf{1}[S > 0]$. If positive support is $\le 20\%$, the thresholding directly selects positive support without background inflation: $M = \mathbf{1}[S > 0]$.

### Q8: What are the explicit status sentinels in ECI v2 and why are they necessary?
**Answer:**
To prevent silent failure modes in clinical deployment, ECI v2 defines explicit sentinels:
- `VALID`: Heatmap has finite dynamic range and positive attributions.
- `INVALID_NON_FINITE`: Heatmap contains `NaN` or `Inf` (indicates exploding gradient or numerical failure). Downstream ECI automatically forces `flagged = True`.
- `UNINFORMATIVE_ZERO`: All attribution values are $\le 0.0$ (no positive evidence found).
- `UNINFORMATIVE_CONSTANT`: Saliency is uniform everywhere (zero spatial discriminability).
Without these sentinels, corrupted arrays could yield bogus numerical scores that appear trustworthy to downstream clinicians.

---

## Category 3: Shortcut Learning & Differentiable Mitigation

### Q9: What is Shortcut Learning in medical deep learning?
**Answer:**
Shortcut learning occurs when a model solves a benchmark task by learning unintended spurious decision rules (shortcuts) that happen to correlate with labels in the training set but fail on out-of-distribution real-world data (Geirhos et al., 2020).
In CXR:
- Portable vs. Stationary bedside tags ("AP" vs "PA").
- Lead markers ("L" / "R") placed by radiographers.
- Edge cropping and scanner border artifacts.
Models learn to classify pneumonia based on the presence of emergency department marker tags rather than lung consolidations.

### Q10: How does your Attention-Gated Loss actively suppress shortcuts during training?
**Answer:**
Instead of post-hoc filtering, we introduce a continuous regularization penalty directly into the backpropagation graph:
1. Final convolutional activations $F \in \mathbb{R}^{C \times h \times w}$ are channel-averaged and normalized via spatial temperature-scaled softmax into a probability distribution $A_{\text{spatial}}$.
2. Bilinearly downsampled corner masks $M_{\text{corner}}$ and lung masks $M_{\text{lung}}$ define anatomical regions.
3. The loss penalizes probability mass allocated to corners ($\sum A \cdot M_{\text{corner}}$) and out-of-lung regions ($\sum A \cdot (1 - M_{\text{lung}})$).
Because the spatial softmax is infinitely differentiable ($C^1$ smooth), backpropagation computes non-zero analytical gradients $\frac{\partial \mathcal{L}}{\partial F}$, actively penalizing convolutional kernels that respond to peripheral markers.

### Q11: Why couldn't you simply threshold Grad-CAM inside the loss function?
**Answer:**
Grad-CAM thresholding involves a Heaviside step function: $M = \mathbf{1}[S \ge \tau]$. The derivative of a step function is zero everywhere except at the discontinuity where it is undefined ($\delta$-distribution). If used inside a loss function, backpropagated gradients evaluate to zero ($\nabla_\theta \mathcal{L} = 0$), breaking gradient descent entirely. Our spatial-softmax formulation provides smooth non-zero gradients everywhere.

---

## Category 4: Dataset, Engineering & Governance

### Q12: Why was patient-level splitting critical on the Kermany dataset?
**Answer:**
The Kermany dataset contains multiple radiographic exposures taken for the same pediatric patient during admission. Standard random shuffling splits images across train, validation, and test sets. When the test set contains images from patients seen during training, the model can memorize individual anatomical quirks, cardiac silhouettes, or patient-specific marker tags. This constitutes severe data leakage and artificially inflates evaluation metrics. Our patient-stratified split enforces strict disjointness ($\text{Patients}(\text{Train}) \cap \text{Patients}(\text{Test}) = \emptyset$), ensuring true out-of-patient generalization.

### Q13: What is the clinical triage decision rule in ECI v2?
**Answer:**
Predictions with $\text{ECI}_{v2} \ge 0.55$ and status `VALID` are classified as `AUTONOMOUS VERIFIED`, signifying that all four explanation methods agree and concentrate within pulmonary margins. Predictions with $\text{ECI}_{v2} < 0.55$ or any non-finite/uninformative status are classified as `FLAGGED FOR CLINICAL REVIEW`. In a hospital PACS workflow, flagged scans are prioritized for immediate manual review by a certified pediatric radiologist.
