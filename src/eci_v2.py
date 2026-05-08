"""
eci_v2.py — Explanation Consensus Index v2 (Novel Contribution).

ECI v2 improves on ECI v1 (2-method overlap+spearman) by:
  1. Supporting 4 XAI methods with learned weights
  2. Using structural similarity (SSIM) for spatial agreement
  3. Adding lung-mask gating: penalizes activations outside lung region
  4. Adding corner penalty: detects radiographic marker dependency
  5. Producing a clinical flag for radiologist review queue

Formula:
  ECI_v2 = weighted_consensus(GradCAM, IG, SHAP, LIME)
           × pairwise_agreement(IoU + SSIM)
           × lung_overlap_gate
           - corner_penalty_alpha

Reference formula from paper:
  ECI_v2 = ω · Consensus(XAI₁..₄) × LungMask_overlap - Corner_penalty
"""
import numpy as np
import cv2
from scipy.stats import spearmanr
from skimage.metrics import structural_similarity as ssim
from itertools import combinations

from src.config import (
    METHOD_WEIGHTS, ECI_LOW_THRESHOLD, ECI_HIGH_THRESHOLD, CORNER_FRACTION
)


# ─────────────────────────────────────────────────────────────────────────────
# Heatmap Utility Functions
# ─────────────────────────────────────────────────────────────────────────────
def normalize_heatmap(hmap: np.ndarray) -> np.ndarray:
    """
    Normalize heatmap to [0, 1]. Only positive attributions are kept.
    If heatmap is all zeros (failed XAI method), returns zeros.
    """
    hmap = np.clip(hmap, 0, None).astype(np.float32)
    mn, mx = hmap.min(), hmap.max()
    if mx - mn < 1e-8:
        return np.zeros_like(hmap)
    return (hmap - mn) / (mx - mn)


def smooth_heatmap(hmap: np.ndarray, sigma: float = 3.0) -> np.ndarray:
    """Gaussian smooth to reduce noise before region analysis."""
    return cv2.GaussianBlur(hmap, (0, 0), sigma)


def top_k_binary_mask(hmap: np.ndarray, k: float = 0.20) -> np.ndarray:
    """
    Binary mask: 1 where heatmap value is in top k% of activations.
    k=0.20 means top 20% most-activated pixels.
    """
    threshold = np.percentile(hmap, (1 - k) * 100)
    return (hmap >= threshold).astype(np.float32)


# ─────────────────────────────────────────────────────────────────────────────
# Pairwise Agreement Metrics
# ─────────────────────────────────────────────────────────────────────────────
def pairwise_iou(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    """
    Intersection over Union of two binary top-k masks.
    High IoU = both methods highlight the same image regions.
    """
    intersection = (mask_a * mask_b).sum()
    union = np.clip(mask_a + mask_b, 0, 1).sum()
    return float(intersection / union) if union > 1e-8 else 0.0


def pairwise_ssim(h1: np.ndarray, h2: np.ndarray) -> float:
    """
    Structural Similarity Index between two normalized heatmaps.
    Captures spatial structure similarity beyond simple overlap.
    data_range=1.0 since inputs are normalized to [0,1].
    """
    return float(ssim(h1, h2, data_range=1.0))


def pairwise_spearman(h1: np.ndarray, h2: np.ndarray) -> float:
    """
    Spearman rank correlation of flattened heatmaps.
    Retained for backward compatibility with ECI v1.
    """
    corr, _ = spearmanr(h1.flatten(), h2.flatten())
    return float(corr) if not np.isnan(corr) else 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Lung Mask Gating — Core ECI v2 Innovation
# ─────────────────────────────────────────────────────────────────────────────
def compute_lung_overlap(hmap: np.ndarray, lung_mask: np.ndarray) -> float:
    """
    Fraction of top-20% heatmap activation that falls inside the lung mask.

    This is the key spurious correlation detector:
    - If model attends to lung regions → high overlap → trustworthy
    - If model attends to corners/markers → low overlap → spurious

    Args:
        hmap     : (H, W) normalized float32 heatmap
        lung_mask: (H, W) uint8 binary mask (255=lung, 0=background)

    Returns:
        overlap: float in [0, 1], higher = more physiologically grounded
    """
    top_mask  = top_k_binary_mask(hmap, k=0.20)
    lung_bin  = (lung_mask > 127).astype(np.float32)

    # Resize mask if shapes differ (safety check)
    if lung_bin.shape != top_mask.shape:
        lung_bin = cv2.resize(lung_bin, (top_mask.shape[1], top_mask.shape[0]),
                              interpolation=cv2.INTER_NEAREST)

    inside    = (top_mask * lung_bin).sum()
    total     = top_mask.sum()
    return float(inside / total) if total > 1e-8 else 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Corner Penalty — Spurious Correlation Detection
# ─────────────────────────────────────────────────────────────────────────────
def compute_corner_penalty(hmap: np.ndarray,
                            fraction: float = CORNER_FRACTION) -> float:
    """
    Fraction of total heatmap energy concentrated in image border region.

    High corner penalty indicates the model relies on:
    - Radiographic markers ("L", "R" labels)
    - X-ray machine artifacts
    - Patient positioning markers
    - Image borders from digitization

    Args:
        hmap    : (H, W) normalized float32 heatmap
        fraction: fraction of image width/height defining "border"

    Returns:
        penalty: float in [0, 1], higher = more spurious corner activation
    """
    h, w             = hmap.shape
    border_h         = int(fraction * h)
    border_w         = int(fraction * w)
    total_energy     = hmap.sum()

    if total_energy < 1e-8:
        return 0.0

    border_mask = np.zeros_like(hmap)
    border_mask[:border_h, :]  = 1   # top border
    border_mask[-border_h:, :] = 1   # bottom border
    border_mask[:, :border_w]  = 1   # left border
    border_mask[:, -border_w:] = 1   # right border

    corner_energy = (hmap * border_mask).sum()
    return float(corner_energy / total_energy)


# ─────────────────────────────────────────────────────────────────────────────
# Main ECI v2 Computation
# ─────────────────────────────────────────────────────────────────────────────
def compute_eci_v2(heatmaps: dict, lung_mask: np.ndarray) -> dict:
    """
    Compute ECI v2 from a dictionary of heatmaps + lung mask.

    Pipeline:
    1. Normalize + smooth all heatmaps
    2. Per-method: compute lung overlap and corner penalty
    3. Pairwise: compute IoU + SSIM for all method pairs
    4. Compute weighted per-method scores
    5. Compute pairwise agreement (avg IoU + avg SSIM)
    6. Final ECI = weighted_score × agreement → clipped to [0, 1]
    7. Flag if ECI < threshold

    Args:
        heatmaps : dict of {method_name: np.ndarray (H,W) float32}
                   Expected keys: "gradcam", "ig", "shap", "lime"
        lung_mask: (H, W) uint8 — 255 inside lung, 0 outside

    Returns:
        result dict with:
            eci_score       : float [0,1] — main metric
            pairwise_ious   : dict of method-pair → IoU scores
            pairwise_ssims  : dict of method-pair → SSIM scores
            pairwise_spearmans : dict of method-pair → Spearman r
            lung_overlaps   : dict of method → lung overlap fraction
            corner_penalties: dict of method → corner penalty fraction
            method_scores   : dict of method → weighted contribution
            agreement       : float — mean pairwise agreement
            flagged         : bool — True if ECI < ECI_LOW_THRESHOLD
            flag_reason     : str — clinical flag message
    """
    methods = [m for m in heatmaps.keys() if heatmaps[m] is not None]
    if not methods:
        return {"eci_score": 0.0, "flagged": True, "flag_reason": "No XAI heatmaps available"}

    # Step 1: Normalize + smooth
    normalized = {}
    for m in methods:
        h = normalize_heatmap(heatmaps[m])
        h = smooth_heatmap(h, sigma=3.0)
        normalized[m] = h

    # Step 2: Per-method lung overlap + corner penalty
    lung_overlaps    = {}
    corner_penalties = {}
    for m, h in normalized.items():
        lung_overlaps[m]    = compute_lung_overlap(h, lung_mask)
        corner_penalties[m] = compute_corner_penalty(h)

    # Step 3: Pairwise agreement (all unique pairs)
    pairs = list(combinations(methods, 2))
    pairwise_ious       = {}
    pairwise_ssims      = {}
    pairwise_spearmans  = {}

    for ma, mb in pairs:
        key = f"{ma}_vs_{mb}"
        tm_a = top_k_binary_mask(normalized[ma])
        tm_b = top_k_binary_mask(normalized[mb])
        pairwise_ious[key]      = pairwise_iou(tm_a, tm_b)
        pairwise_ssims[key]     = pairwise_ssim(normalized[ma], normalized[mb])
        pairwise_spearmans[key] = pairwise_spearman(normalized[ma], normalized[mb])

    # Step 4: Weighted per-method scores
    # Score = weight × lung_overlap × (1 - corner_penalty)
    method_scores = {}
    for m in methods:
        w = METHOD_WEIGHTS.get(m, 1.0 / len(methods))
        method_scores[m] = w * lung_overlaps[m] * (1.0 - corner_penalties[m])

    # Step 5: Pairwise agreement
    iou_mean  = float(np.mean(list(pairwise_ious.values()))) if pairwise_ious else 0.0
    ssim_mean = float(np.mean(list(pairwise_ssims.values()))) if pairwise_ssims else 0.0
    # Weight SSIM more than IoU (captures spatial structure)
    agreement = 0.4 * iou_mean + 0.6 * ssim_mean

    # Step 6: Final ECI
    weighted_sum = sum(method_scores.values())  # sum of weighted contributions
    eci_score    = float(np.clip(weighted_sum * agreement, 0.0, 1.0))

    # Step 7: Clinical flag
    flagged = eci_score < ECI_LOW_THRESHOLD
    if flagged:
        flag_reason = (
            f"Low ECI ({eci_score:.3f} < {ECI_LOW_THRESHOLD}) — "
            "explanation methods disagree. Refer to radiologist."
        )
    elif eci_score < ECI_HIGH_THRESHOLD:
        flag_reason = f"Moderate ECI ({eci_score:.3f}) — review recommended"
    else:
        flag_reason = f"Reliable ({eci_score:.3f} ≥ {ECI_HIGH_THRESHOLD})"

    return {
        "eci_score":          eci_score,
        "pairwise_ious":      pairwise_ious,
        "pairwise_ssims":     pairwise_ssims,
        "pairwise_spearmans": pairwise_spearmans,
        "lung_overlaps":      lung_overlaps,
        "corner_penalties":   corner_penalties,
        "method_scores":      method_scores,
        "agreement":          agreement,
        "flagged":            flagged,
        "flag_reason":        flag_reason,
    }
