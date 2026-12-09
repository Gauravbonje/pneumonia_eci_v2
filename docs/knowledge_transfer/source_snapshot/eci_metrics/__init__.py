"""
eci_metrics package initialization.
Exports all consensus metrics, anatomical gating, status checkers, and ECI v2 computation routines.
"""
from eci_metrics.calculator import (
    normalize_heatmap, smooth_heatmap, top_k_binary_mask,
    pairwise_iou, pairwise_ssim, pairwise_spearman,
    compute_lung_overlap, compute_corner_penalty, compute_eci_v2,
    check_heatmap_status, STATUS_VALID, STATUS_INVALID_NON_FINITE,
    STATUS_UNINFORMATIVE_ZERO, STATUS_UNINFORMATIVE_CONSTANT, STATUS_EMPTY
)
