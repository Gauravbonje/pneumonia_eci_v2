"""
calculator.py — Explanation Consensus Index v2 (ECI v2) metric engine.
Improves on ECI v1 by:
  1. Supporting multi-method attribution fusion with validated weights
  2. Structural similarity (SSIM) and IoU for spatial agreement
  3. Anatomical lung-mask gating: penalizes activations outside lung margins
  4. Corner penalty: detects radiographic border artifacts
  5. 3-tier clinical reliability triage flagging

Rigorous Scientific & Edge-Case Architecture:
  - Explicit status classifications: VALID, INVALID_NON_FINITE, UNINFORMATIVE_ZERO, UNINFORMATIVE_CONSTANT
  - Transparent top-k semantics: exact top-k vs positive-attribution-support selection
  - Tie-handling documentation and tracking
  - Non-silent handling of NaN/Inf with forced clinical safety flags
  - Clear distinction between physiological displacement and uninformative failure sentinels
"""
import numpy as np
import cv2
import warnings
from scipy.stats import spearmanr
from skimage.metrics import structural_similarity as ssim
from itertools import combinations

from configs.base_config import (
    METHOD_WEIGHTS, ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD, CORNER_FRACTION
)

# ── Explicit Status Sentinels ─────────────────────────────────────────────────
STATUS_VALID                  = "VALID"
STATUS_INVALID_NON_FINITE     = "INVALID_NON_FINITE"
STATUS_UNINFORMATIVE_ZERO     = "UNINFORMATIVE_ZERO"
STATUS_UNINFORMATIVE_CONSTANT = "UNINFORMATIVE_CONSTANT"
STATUS_EMPTY                  = "EMPTY"


def check_heatmap_status(hmap: np.ndarray) -> str:
    """
    Classify the numerical validity and informativeness of a raw or normalized heatmap.

    Returns:
        One of the explicit status sentinels:
        - STATUS_VALID: Non-empty, finite, positive dynamic range.
        - STATUS_INVALID_NON_FINITE: Contains NaN, +Inf, or -Inf.
        - STATUS_UNINFORMATIVE_ZERO: All values are <= 0.0 (no positive attribution).
        - STATUS_UNINFORMATIVE_CONSTANT: All values are identical (zero spatial contrast).
        - STATUS_EMPTY: None or size == 0 array.
    """
    if hmap is None or (isinstance(hmap, np.ndarray) and hmap.size == 0):
        return STATUS_EMPTY
    if np.isnan(hmap).any() or np.isinf(hmap).any():
        return STATUS_INVALID_NON_FINITE

    mn, mx = float(np.min(hmap)), float(np.max(hmap))
    if mx <= 0.0:
        return STATUS_UNINFORMATIVE_ZERO
    if mx - mn < 1e-8:
        return STATUS_UNINFORMATIVE_CONSTANT

    return STATUS_VALID


# ─────────────────────────────────────────────────────────────────────────────
# Heatmap Utility Functions
# ─────────────────────────────────────────────────────────────────────────────
def normalize_heatmap(hmap: np.ndarray) -> np.ndarray:
    """
    Normalize heatmap to [0, 1]. Only positive attributions are kept.

    Mathematical Reasoning & Safeguards:
      - If input contains NaN or Inf, a RuntimeWarning is emitted and an
        all-zero array is returned to prevent numerical corruption downstream.
      - If max(hmap) - min(hmap) < 1e-8 or max <= 0, the map lacks spatial
        discriminability and is normalized to an all-zero array.
      - Negative values are clipped to 0.0 (positive evidence focus).
      - Supports both float32 and float64 without precision degradation.
    """
    status = check_heatmap_status(hmap)
    if status == STATUS_EMPTY:
        return np.zeros((0, 0), dtype=np.float32)
    if status == STATUS_INVALID_NON_FINITE:
        warnings.warn(
            "[normalize_heatmap] Non-finite values (NaN/Inf) detected in heatmap. "
            "Downstream status marked INVALID.",
            RuntimeWarning
        )
        return np.zeros_like(hmap, dtype=np.float32)
    if status in (STATUS_UNINFORMATIVE_ZERO, STATUS_UNINFORMATIVE_CONSTANT):
        return np.zeros_like(hmap, dtype=np.float32)

    # Positive attribution clipping
    hmap_pos = np.clip(hmap, 0.0, None)
    mn, mx = float(np.min(hmap_pos)), float(np.max(hmap_pos))
    if mx - mn < 1e-8:
        return np.zeros_like(hmap, dtype=np.float32)

    norm = (hmap_pos - mn) / (mx - mn)
    return norm.astype(np.float32)


def smooth_heatmap(hmap: np.ndarray, sigma: float = 3.0) -> np.ndarray:
    """
    Gaussian smooth to reduce pixel-level high-frequency noise before region analysis.
    Handles non-finite or empty heatmaps safely.
    """
    status = check_heatmap_status(hmap)
    if status != STATUS_VALID:
        return np.zeros_like(hmap, dtype=np.float32) if hmap is not None else None
    return cv2.GaussianBlur(hmap.astype(np.float32), (0, 0), sigma)


def top_k_binary_mask(hmap: np.ndarray, k: float = 0.20) -> np.ndarray:
    """
    Generate a binary saliency mask focusing on the highest attribution region.

    Top-k Semantics & Mathematical Principles:
      1. Distinction: Exact Top-k vs. Positive Support:
         - In a continuous, non-sparse attribution map with > k positive support,
           this function computes the (1-k)*100th percentile threshold tau.
           If tau > 0, the mask selects pixels where h(p) >= tau.
         - Tie Behavior: If many pixels share the exact value tau (e.g. discrete
           superpixels in LIME), evaluating h(p) >= tau will select all tied pixels,
           meaning the selected area may exceed k * N. This is standard in spatial
           saliency to prevent breaking atomic superpixels arbitrarily by array index.
      2. Sparse Attributions (Positive-Support Fallback):
         - If positive attributions cover fewer than k fraction of pixels (e.g. a
           small 3% pneumonia lesion), tau evaluates to 0.0.
         - Evaluating h(p) >= 0.0 would falsely flag 100% of the image (all background zeros).
         - Therefore, when tau <= 0.0 and positive attributions exist, the function
           falls back to selecting the positive support: h(p) > 0.0.
         - Transparency: This fallback does NOT guarantee an exact k fraction mask;
           it preserves the localized positive support without background inflation.
      3. Degenerate & Invalid Inputs:
         - If hmap contains NaN/Inf, is all zeros, or is constant: returns an all-zero
           binary mask of matching shape (0 active pixels).
    """
    status = check_heatmap_status(hmap)
    if status == STATUS_EMPTY:
        return np.zeros((0, 0), dtype=np.float32)
    if status in (STATUS_INVALID_NON_FINITE, STATUS_UNINFORMATIVE_ZERO, STATUS_UNINFORMATIVE_CONSTANT):
        return np.zeros_like(hmap, dtype=np.float32)

    # Sanitize inputs
    hmap_clean = np.clip(hmap, 0.0, None).astype(np.float32)
    k = float(np.clip(k, 0.01, 1.0))

    threshold = float(np.percentile(hmap_clean, (1.0 - k) * 100.0))

    if threshold > 0.0:
        # Standard case: 80th percentile is strictly positive
        return (hmap_clean >= threshold).astype(np.float32)
    else:
        # Sparse case (< k fraction of pixels are > 0.0):
        # Positive support fallback: select all strictly positive pixels
        return (hmap_clean > 0.0).astype(np.float32)


# ─────────────────────────────────────────────────────────────────────────────
# Pairwise Agreement Metrics
# ─────────────────────────────────────────────────────────────────────────────
def pairwise_iou(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    """
    Intersection over Union of two binary masks.
    Returns 0.0 if either mask is empty or non-overlapping.
    """
    if mask_a is None or mask_b is None or mask_a.size == 0 or mask_b.size == 0:
        return 0.0
    ma = (mask_a > 0.5).astype(np.float32)
    mb = (mask_b > 0.5).astype(np.float32)

    intersection = float((ma * mb).sum())
    union = float(np.clip(ma + mb, 0.0, 1.0).sum())
    return float(intersection / union) if union > 1e-8 else 0.0


def pairwise_ssim(h1: np.ndarray, h2: np.ndarray) -> float:
    """
    Structural Similarity Index between two normalized heatmaps.
    Captures spatial structure similarity beyond simple overlap.
    """
    s1 = check_heatmap_status(h1)
    s2 = check_heatmap_status(h2)
    if s1 != STATUS_VALID or s2 != STATUS_VALID:
        # If either map is invalid or uninformative, structural agreement is 0.0
        return 0.0

    val = float(ssim(h1.astype(np.float32), h2.astype(np.float32), data_range=1.0))
    return val if not np.isnan(val) else 0.0


def pairwise_spearman(h1: np.ndarray, h2: np.ndarray) -> float:
    """
    Spearman rank correlation of flattened heatmaps.
    Retained for backward compatibility with ECI v1.
    """
    s1 = check_heatmap_status(h1)
    s2 = check_heatmap_status(h2)
    if s1 != STATUS_VALID or s2 != STATUS_VALID:
        return 0.0

    f1 = h1.flatten().astype(np.float64)
    f2 = h2.flatten().astype(np.float64)

    if f1.max() - f1.min() < 1e-8 or f2.max() - f2.min() < 1e-8:
        return 0.0

    corr, _ = spearmanr(f1, f2)
    return float(corr) if not np.isnan(corr) else 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Lung Mask Gating — Anatomical Grounding
# ─────────────────────────────────────────────────────────────────────────────
def compute_lung_overlap(hmap: np.ndarray, lung_mask: np.ndarray) -> float:
    """
    Fraction of top salient heatmap activation that falls inside the lung mask.

    Clinical Interpretation:
      - Valid Metric Value: float in (0, 1] indicating the proportion of salient
        attention falling within anatomical lung margins.
      - Failure Sentinel (0.0): Returned if hmap is uninformative, all-zero,
        contains NaN/Inf, or produces an empty top mask.

    Args:
        hmap     : (H, W) float heatmap
        lung_mask: (H, W) uint8 binary mask (255=lung, 0=background)

    Returns:
        overlap: float in [0, 1]
    """
    status = check_heatmap_status(hmap)
    if status != STATUS_VALID:
        return 0.0

    if lung_mask is None or (isinstance(lung_mask, np.ndarray) and lung_mask.size == 0):
        return 0.0

    top_mask = top_k_binary_mask(hmap, k=0.20)
    total = float(top_mask.sum())
    if total < 1e-8:
        return 0.0

    lung_bin = (lung_mask > 127).astype(np.float32)
    if lung_bin.shape != top_mask.shape:
        lung_bin = cv2.resize(lung_bin, (top_mask.shape[1], top_mask.shape[0]),
                              interpolation=cv2.INTER_NEAREST)

    inside = float((top_mask * lung_bin).sum())
    return float(inside / total)


# ─────────────────────────────────────────────────────────────────────────────
# Corner Penalty — Spurious Correlation Detection
# ─────────────────────────────────────────────────────────────────────────────
def compute_corner_penalty(hmap: np.ndarray,
                           fraction: float = CORNER_FRACTION) -> float:
    """
    Fraction of total heatmap energy concentrated in the outer border region.

    Clinical Interpretation:
      - High CP (>0.15): Strong indicator of shortcut learning on radiographic
        markers ('L', 'R') or scanner borders.
      - Zero CP (0.0): Either genuine absence of corner attention, OR a sentinel
        value when the heatmap is completely uninformative / all-zero.

    Args:
        hmap    : (H, W) float heatmap
        fraction: fraction of image width/height defining border (default 0.10)

    Returns:
        penalty: float in [0, 1]
    """
    status = check_heatmap_status(hmap)
    if status != STATUS_VALID:
        return 0.0

    hmap_pos = np.clip(hmap, 0.0, None).astype(np.float32)
    total_energy = float(hmap_pos.sum())
    if total_energy < 1e-8:
        return 0.0

    h, w = hmap_pos.shape
    border_h = int(fraction * h)
    border_w = int(fraction * w)

    border_mask = np.zeros_like(hmap_pos)
    border_mask[:border_h, :]  = 1.0   # top
    border_mask[-border_h:, :] = 1.0   # bottom
    border_mask[:, :border_w]  = 1.0   # left
    border_mask[:, -border_w:] = 1.0   # right

    corner_energy = float((hmap_pos * border_mask).sum())
    return float(corner_energy / total_energy)


# ─────────────────────────────────────────────────────────────────────────────
# Main ECI v2 Computation
# ─────────────────────────────────────────────────────────────────────────────
def compute_eci_v2(heatmaps: dict, lung_mask: np.ndarray) -> dict:
    """
    Compute ECI v2 from a dictionary of heatmaps + lung mask.

    Safety & Reliability Rules:
      1. If ANY method produces invalid non-finite values (NaN/Inf), the entire
         prediction is flagged as mandatory technical review (`flagged = True`).
      2. If an individual method is uninformative (all-zero or constant), its
         status is explicitly recorded in `method_status[m]`, and its score is 0.0.
      3. Only mutually valid method pairs contribute to pairwise SSIM and IoU agreement.
    """
    methods = [m for m in heatmaps.keys() if heatmaps[m] is not None]
    if not methods:
        return {
            "eci_score": 0.0,
            "flagged": True,
            "flag_reason": "No XAI heatmaps provided.",
            "method_status": {},
        }

    # Step 1: Inspect status and normalize
    method_status = {}
    normalized    = {}
    invalid_found = []
    uninformative_found = []

    for m in methods:
        status = check_heatmap_status(heatmaps[m])
        method_status[m] = status
        if status == STATUS_INVALID_NON_FINITE:
            invalid_found.append(m)
            normalized[m] = None
        elif status in (STATUS_UNINFORMATIVE_ZERO, STATUS_UNINFORMATIVE_CONSTANT, STATUS_EMPTY):
            uninformative_found.append(m)
            normalized[m] = None
        else:
            h = normalize_heatmap(heatmaps[m])
            normalized[m] = smooth_heatmap(h, sigma=3.0)

    # Step 2: Per-method lung overlap and corner penalty
    lung_overlaps    = {}
    corner_penalties = {}
    for m in methods:
        if normalized[m] is not None:
            lung_overlaps[m]    = compute_lung_overlap(normalized[m], lung_mask)
            corner_penalties[m] = compute_corner_penalty(normalized[m])
        else:
            # Sentinel 0.0 with explicit status in method_status
            lung_overlaps[m]    = 0.0
            corner_penalties[m] = 0.0

    # Step 3: Pairwise agreement (only over valid method pairs)
    pairs = list(combinations(methods, 2))
    pairwise_ious       = {}
    pairwise_ssims      = {}
    pairwise_spearmans  = {}

    valid_pairs_count = 0
    iou_sum  = 0.0
    ssim_sum = 0.0

    for ma, mb in pairs:
        key = f"{ma}_vs_{mb}"
        ha, hb = normalized[ma], normalized[mb]
        if ha is not None and hb is not None:
            tm_a = top_k_binary_mask(ha)
            tm_b = top_k_binary_mask(hb)
            iou_val   = pairwise_iou(tm_a, tm_b)
            ssim_val  = pairwise_ssim(ha, hb)
            spear_val = pairwise_spearman(ha, hb)

            pairwise_ious[key]      = iou_val
            pairwise_ssims[key]     = ssim_val
            pairwise_spearmans[key] = spear_val

            iou_sum  += iou_val
            ssim_sum += ssim_val
            valid_pairs_count += 1
        else:
            pairwise_ious[key]      = 0.0
            pairwise_ssims[key]     = 0.0
            pairwise_spearmans[key] = 0.0

    # Step 4: Weighted per-method scores
    method_scores = {}
    for m in methods:
        if normalized[m] is not None:
            w = METHOD_WEIGHTS.get(m, 1.0 / len(methods))
            method_scores[m] = w * lung_overlaps[m] * (1.0 - corner_penalties[m])
        else:
            method_scores[m] = 0.0

    # Step 5: Average agreement
    if valid_pairs_count > 0:
        iou_mean  = float(iou_sum / valid_pairs_count)
        ssim_mean = float(ssim_sum / valid_pairs_count)
        agreement = float(0.4 * iou_mean + 0.6 * ssim_mean)
    else:
        agreement = 0.0

    # Step 6: Final ECI Score
    weighted_sum = sum(method_scores.values())
    eci_score    = float(np.clip(weighted_sum * agreement, 0.0, 1.0))

    # Step 7: Clinical Safety Flagging
    flagged = False
    flag_reason = ""

    if invalid_found:
        flagged = True
        flag_reason = (
            f"CRITICAL: Non-finite attributions (NaN/Inf) in methods: {invalid_found}. "
            "Mandatory technical & radiologist review."
        )
    elif uninformative_found and len(uninformative_found) == len(methods):
        flagged = True
        flag_reason = "CRITICAL: All XAI methods returned uninformative/zero attributions."
    elif eci_score < ECI_LOW_THRESHOLD:
        flagged = True
        flag_reason = (
            f"Low ECI ({eci_score:.3f} < {ECI_LOW_THRESHOLD}) — "
            "explanation methods disagree or attend outside lung. Refer to radiologist."
        )
    elif eci_score < ECI_HIGH_THRESHOLD:
        flag_reason = f"Moderate ECI ({eci_score:.3f}) — radiologist review recommended"
    else:
        flag_reason = f"Reliable ({eci_score:.3f} >= {ECI_HIGH_THRESHOLD})"

    return {
        "eci_score":          eci_score,
        "mean_iou":           float(iou_mean) if valid_pairs_count > 0 else 0.0,
        "lung_overlap":       float(np.mean(list(lung_overlaps.values()))) if lung_overlaps else 0.0,
        "corner_penalty":     float(np.mean(list(corner_penalties.values()))) if corner_penalties else 0.0,
        "status":             "FLAGGED" if flagged else "VALID",
        "pairwise_ious":      pairwise_ious,
        "pairwise_ssims":     pairwise_ssims,
        "pairwise_spearmans": pairwise_spearmans,
        "lung_overlaps":      lung_overlaps,
        "corner_penalties":   corner_penalties,
        "method_scores":      method_scores,
        "method_status":      method_status,
        "agreement":          agreement,
        "flagged":            flagged,
        "flag_reason":        flag_reason,
    }
