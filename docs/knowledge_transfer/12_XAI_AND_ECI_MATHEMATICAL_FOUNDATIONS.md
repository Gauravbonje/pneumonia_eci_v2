# 12 — XAI Methods, ECI Mathematical Foundations & Discrepancies

## 1. The Four Attribution Paradigms (`xai_engine/explainer.py`)
Every method runs with `model.eval()` and returns `(380, 380) float32` heatmaps normalized by `normalize_heatmap()`.
1. **Grad-CAM (`GradCAM` class, lines 18–80):** Hooks forward activations $A^k$ and backward gradients $\partial \sigma(F_\theta(x)) / \partial A^k$ on `model._blocks[-1]._project_conv` (`12x12`), applies global average channel pooling $\alpha_k$, ReLU $\text{ReLU}(\sum_k \alpha_k A^k)$, and bilinear upsampling to `380x380`. Measured worker runtime: ~`0.78–0.80s`.
2. **Integrated Gradients (`compute_ig`, lines 85–122):** Captum `IntegratedGradients` with black-tensor baseline (`torch.zeros_like`), `internal_batch_size=4`, `n_steps=15` (`fast_mode=True` in worker/Streamlit) vs `30` (full worker) vs `50` (`configs/base_config.py`), collapsed via channel mean of $|\text{attrs}|$. Measured worker fast runtime: ~`4.59–4.78s`.
3. **GradientSHAP (`compute_shap`, lines 128–158):** Captum `GradientShap` over Gaussian baseline noise $\mathcal{N}(0, 0.1^2 I)$, `n_bg=4` (`fast_mode=True`) vs `8` (`base_config.py`), channel mean of $|\text{attrs}|$. Measured worker fast runtime: ~`1.62–1.69s`.
4. **LIME (`compute_lime`, lines 164–227):** `lime_image.LimeImageExplainer` over SLIC superpixels (`n_segments=80, compactness=30, sigma=1`), `positive_only=True`, `num_features=10`, `n_samples=50` (`fast_mode=True`) vs `80` (`base_config.py`). Measured worker fast runtime: ~`4.87–5.25s`.

## 2. Heatmap Normalization, Positive-Support Binarization & Sentinels (`eci_metrics/calculator.py`)
1. **Sentinel Status Check (`check_heatmap_status`, lines 36–60):**
   - `EMPTY`: `None` or `size == 0`
   - `INVALID_NON_FINITE`: any `NaN` or `Inf` -> **forces mandatory review**
   - `UNINFORMATIVE_ZERO`: $\max(H) \le 0$
   - `UNINFORMATIVE_CONSTANT`: $\max(H) - \min(H) < 10^{-8}$
   - `VALID`: finite positive contrast.
2. **Positive-Support Top-$k$ Fix (`top_k_binary_mask`, lines 111–155, fixing legacy `src/eci_v2.py` Percentile Collapse):**
   - Legacy `src/eci_v2.py` computed `threshold = np.percentile(hmap, 80)` directly; if $>80\%$ of pixels were `0`, `threshold == 0.0`, so `hmap >= 0.0` selected **100% of the entire image**!
   - Implemented fix: compute $\tau = \text{Percentile}_{100(1-k)}(\text{clip}(H, 0, \infty))$ for $k=0.20$:
   $$M_m(x, y) = \begin{cases} \mathbf{1}[H^+_m(x, y) \ge \tau], & \text{if } \tau > 0 \\ \mathbf{1}[H^+_m(x, y) > 0], & \text{if } \tau \le 0 \end{cases}$$

## 3. Exact Implemented ECI v2 Mathematical Equations (`eci_metrics/calculator.py:160–442`)
**CRITICAL SOURCE-OF-TRUTH RECONCILIATION:** The implemented Python code uses a **multiplicative weighted formulation** (lines 381–400), whereas `paper/main.tex` Eq. 16 wrote an alternative linear presentation `0.50 J + 0.30 LO - 0.20 CP`. Below is the **exact formula executed by both the research pipeline and ECI TrustOps**:

1. **Gaussian Smoothing:** Valid normalized heatmaps are smoothed with $\sigma = 3.0$ (`smooth_heatmap`).
2. **Anatomical Lung Overlap ($\text{LO}_m$):** With top-20% mask $M_m$ and binary lung mask $M_{\text{lung}} = \mathbf{1}[\text{mask} > 127]$:
   $$\text{LO}_m = \frac{\sum (M_m \odot M_{\text{lung}})}{\sum M_m}$$
3. **Peripheral Corner Penalty ($\text{CP}_m$):** With border mask $B$ covering the outer $10\%$ strips (`border_h = int(0.10*H)`, `border_w = int(0.10*W)` on all 4 edges — note: outer 10% border perimeter, not just 4 isolated corner squares!):
   $$\text{CP}_m = \frac{\sum (H_m \odot B)}{\sum H_m}$$
4. **Per-Method Weighting (`METHOD_WEIGHTS`:** Grad-CAM `0.30`, IG `0.30`, SHAP `0.25`, LIME `0.15`):
   $$S_m = w_m \cdot \text{LO}_m \cdot (1 - \text{CP}_m)$$
5. **Pairwise Agreement ($A$):** Over all valid method pairs $P$ (`|P| = 6` when all 4 are valid):
   $$\bar{J} = \frac{1}{|P|} \sum_{(a,b) \in P} \frac{|M_a \cap M_b|}{|M_a \cup M_b|}, \quad \overline{\text{SSIM}} = \frac{1}{|P|} \sum_{(a,b) \in P} \text{SSIM}(H_a, H_b)$$
   $$A = 0.4 \cdot \bar{J} + 0.6 \cdot \overline{\text{SSIM}}$$
6. **Composite ECI v2 Score:**
   $$\text{ECI}_{v2} = \text{clip}\left( \left(\sum_{m} S_m\right) \cdot A, \; 0.0, \; 1.0 \right)$$

## 4. Synthetic Worked Example Verified Against Formula
Suppose for all 4 valid methods (`sum(w_m) = 1.0`): $\text{LO}_m = 0.50$, $\text{CP}_m = 0.20$, $\bar{J} = 0.25$, $\overline{\text{SSIM}} = 0.40$:
- $S_m = w_m \times 0.50 \times (1 - 0.20) = 0.40\,w_m \implies \sum_m S_m = 0.40$
- $A = 0.4(0.25) + 0.6(0.40) = 0.10 + 0.24 = 0.34$
- $\text{ECI}_{v2} = 0.40 \times 0.34 = \mathbf{0.1360}$
Notice why multiplicative ECI scores naturally cluster around **`0.03–0.15`** on raw cross-paradigm CXR heatmaps (`0.0333` on `person100_bacteria_482.jpeg`, `0.0469` on `person1_virus_7.jpeg`), whereas `configs/base_config.py` threshold `ECI_LOW_THRESHOLD = 0.45` (and paper $\tau = 0.60$) causes nearly `100%` conservative review flagging unless recalibrated! We document this explicitly in `PolicyVersion.notes` and `ENVIRONMENT_REPORT.md` without secretly mutating `calculator.py`.

## 5. Deterministic Policy Engine (`platform_shared/policies.py`)
Evaluates rules in strict order (100% independent of LLM):
1. `POL-INV-001` (`ANALYSIS_INVALID`, review=True): Any `INVALID_NON_FINITE` XAI or non-finite metric.
2. `POL-EVID-002` (`INSUFFICIENT_EVIDENCE`, review=True): `require_all_four_methods=True` and any method missing/uninformative.
3. `POL-MASK-003` (`INFO`, logged if `lung_mask_source != "r231"`).
4. `POL-ECI-LOW` (`eci_score < 0.45`), `POL-CORNER-HIGH` (`corner_penalty >= 0.25`), `POL-LUNG-LOW` (`lung_overlap < 0.20`) -> any trigger returns **`REVIEW_REQUIRED`**.
5. Otherwise `NO_ADDITIONAL_FLAG` (low band `< 0.70` emits `POL-ECI-MOD`). Never equates high ECI with clinical accuracy or safety.
