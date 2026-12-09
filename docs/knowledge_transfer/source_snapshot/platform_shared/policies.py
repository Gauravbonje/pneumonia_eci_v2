"""Deterministic Explanation Reliability Policy Engine (100% LLM-independent)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any


EXPECTED_XAI_METHODS = ("gradcam", "ig", "shap", "lime")


@dataclass(frozen=True)
class PolicyConfig:
    policy_key: str
    version_tag: str
    eci_version: str
    eci_low_threshold: float
    eci_high_threshold: float
    corner_penalty_threshold: float
    lung_overlap_min_threshold: float
    require_all_four_methods: bool
    threshold_basis: str


@dataclass(frozen=True)
class PolicyDecision:
    policy_status: str  # REVIEW_REQUIRED | NO_ADDITIONAL_FLAG | INSUFFICIENT_EVIDENCE | ANALYSIS_INVALID
    review_required: bool
    triggered_rules: list[dict[str, Any]]
    missing_or_invalid_evidence: list[str]
    deterministic_explanation: str
    policy_version_label: str


def _is_valid_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def evaluate_policy(
    *,
    eci_score: float | None,
    mean_iou: float | None,
    lung_overlap: float | None,
    corner_penalty: float | None,
    method_status: dict[str, str],
    lung_mask_source: str,
    model_probability: float | None,
    config: PolicyConfig,
) -> PolicyDecision:
    """
    Evaluate deterministic governance rules strictly from verified ECI and XAI metrics.
    Never equates low/high ECI with medical correctness or safety certification.
    """
    triggered: list[dict[str, Any]] = []
    missing_or_invalid: list[str] = []

    if not _is_valid_number(model_probability):
        missing_or_invalid.append("model_probability:non_finite")

    for method in EXPECTED_XAI_METHODS:
        status = method_status.get(method)
        if status is None:
            missing_or_invalid.append(f"{method}:MISSING")
        elif status != "VALID":
            missing_or_invalid.append(f"{method}:{status}")

    metrics_finite = all(
        _is_valid_number(v) for v in (eci_score, mean_iou, lung_overlap, corner_penalty)
    )
    if not metrics_finite:
        missing_or_invalid.append("eci_metrics:non_finite_or_missing")

    has_non_finite_xai = any(s == "INVALID_NON_FINITE" for s in method_status.values())
    if has_non_finite_xai or not metrics_finite:
        triggered.append(
            {
                "rule_id": "POL-INV-001",
                "severity": "CRITICAL",
                "description": "Non-finite or corrupted explanation metrics detected.",
            }
        )
        return PolicyDecision(
            policy_status="ANALYSIS_INVALID",
            review_required=True,
            triggered_rules=triggered,
            missing_or_invalid_evidence=missing_or_invalid,
            deterministic_explanation=(
                "Analysis explanation outputs contain non-finite or corrupted values. "
                "Mandatory technical and research review is required."
            ),
            policy_version_label=f"{config.policy_key}@{config.version_tag}",
        )

    if config.require_all_four_methods and missing_or_invalid:
        triggered.append(
            {
                "rule_id": "POL-EVID-002",
                "severity": "HIGH",
                "description": "One or more required XAI explanation paradigms failed or returned uninformative maps.",
            }
        )
        return PolicyDecision(
            policy_status="INSUFFICIENT_EVIDENCE",
            review_required=True,
            triggered_rules=triggered,
            missing_or_invalid_evidence=missing_or_invalid,
            deterministic_explanation=(
                "Insufficient valid XAI evidence across all four required attribution methods. "
                "Human research review is required."
            ),
            policy_version_label=f"{config.policy_key}@{config.version_tag}",
        )

    assert eci_score is not None and lung_overlap is not None and corner_penalty is not None

    if lung_mask_source != "r231":
        triggered.append(
            {
                "rule_id": "POL-MASK-003",
                "severity": "INFO",
                "description": f"Lung segmentation used fallback heuristic ({lung_mask_source}); anatomical boundary precision is reduced.",
            }
        )

    review_reasons: list[str] = []

    if eci_score < config.eci_low_threshold:
        triggered.append(
            {
                "rule_id": "POL-ECI-LOW",
                "severity": "HIGH",
                "description": (
                    f"Composite ECI score ({eci_score:.4f}) is below configured threshold "
                    f"({config.eci_low_threshold:.2f}; basis={config.threshold_basis})."
                ),
            }
        )
        review_reasons.append(
            f"low cross-method explanation consensus/overlap (ECI={eci_score:.4f} < {config.eci_low_threshold:.2f})"
        )

    if corner_penalty >= config.corner_penalty_threshold:
        triggered.append(
            {
                "rule_id": "POL-CORNER-HIGH",
                "severity": "HIGH",
                "description": (
                    f"Peripheral corner attribution ({corner_penalty:.4f}) meets or exceeds "
                    f"threshold ({config.corner_penalty_threshold:.2f}), indicating possible shortcut focus."
                ),
            }
        )
        review_reasons.append(
            f"elevated peripheral corner attribution (CP={corner_penalty:.4f} >= {config.corner_penalty_threshold:.2f})"
        )

    if lung_overlap < config.lung_overlap_min_threshold:
        triggered.append(
            {
                "rule_id": "POL-LUNG-LOW",
                "severity": "MEDIUM",
                "description": (
                    f"Anatomical lung mask overlap ({lung_overlap:.4f}) is below minimum "
                    f"({config.lung_overlap_min_threshold:.2f})."
                ),
            }
        )
        review_reasons.append(
            f"reduced anatomical lung overlap (LO={lung_overlap:.4f} < {config.lung_overlap_min_threshold:.2f})"
        )

    if review_reasons:
        return PolicyDecision(
            policy_status="REVIEW_REQUIRED",
            review_required=True,
            triggered_rules=triggered,
            missing_or_invalid_evidence=missing_or_invalid,
            deterministic_explanation=(
                "Additional human research review required due to: "
                + "; ".join(review_reasons)
                + ". Note: explanation indicators audit model attribution behavior and do not prove diagnostic correctness or error."
            ),
            policy_version_label=f"{config.policy_key}@{config.version_tag}",
        )

    if eci_score < config.eci_high_threshold:
        triggered.append(
            {
                "rule_id": "POL-ECI-MOD",
                "severity": "LOW",
                "description": (
                    f"Composite ECI ({eci_score:.4f}) falls in moderate band "
                    f"[{config.eci_low_threshold:.2f}, {config.eci_high_threshold:.2f})."
                ),
            }
        )

    return PolicyDecision(
        policy_status="NO_ADDITIONAL_FLAG",
        review_required=False,
        triggered_rules=triggered,
        missing_or_invalid_evidence=missing_or_invalid,
        deterministic_explanation=(
            f"No automated explanation risk flags exceeded policy thresholds (ECI={eci_score:.4f}, "
            f"LO={lung_overlap:.4f}, CP={corner_penalty:.4f}). This indicator does not constitute clinical validation."
        ),
        policy_version_label=f"{config.policy_key}@{config.version_tag}",
    )
