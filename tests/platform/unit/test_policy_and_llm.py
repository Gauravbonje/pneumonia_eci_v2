"""Unit tests for Policy Engine, LLM Adapter, Circuit Breaker, Cache Keys, and Security Helpers."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest

from platform_shared.cache_keys import build_analysis_cache_key, compute_xai_config_hash
from platform_shared.llm_adapter import (
    CircuitBreaker,
    LlmEvidenceInput,
    generate_evidence_summary,
)
from platform_shared.policies import PolicyConfig, evaluate_policy
from platform_shared.security import hash_password, normalize_phone, sanitize_filename, verify_password


def _default_policy() -> PolicyConfig:
    return PolicyConfig(
        policy_key="eci_research_default",
        version_tag="v2.0",
        eci_version="v2",
        eci_low_threshold=0.45,
        eci_high_threshold=0.70,
        corner_penalty_threshold=0.25,
        lung_overlap_min_threshold=0.20,
        require_all_four_methods=True,
        threshold_basis="configs.base_config",
    )


def _sample_evidence() -> LlmEvidenceInput:
    return LlmEvidenceInput(
        predicted_label="PNEUMONIA",
        model_probability=0.8444,
        eci_score=0.0333,
        mean_iou=0.1595,
        lung_overlap=0.2936,
        corner_penalty=0.4948,
        lung_mask_source="ellipse_fallback",
        policy_status="REVIEW_REQUIRED",
        triggered_rule_ids=["POL-ECI-LOW", "POL-CORNER-HIGH"],
        method_status={"gradcam": "VALID", "ig": "VALID", "shap": "VALID", "lime": "VALID"},
        model_version_tag="efficientnet-b4-mitigated:v2.0-mitigated",
        policy_version_label="eci_research_default@v2.0",
    )


def test_policy_low_eci_and_corner_high():
    decision = evaluate_policy(
        eci_score=0.12,
        mean_iou=0.22,
        lung_overlap=0.40,
        corner_penalty=0.35,
        method_status={"gradcam": "VALID", "ig": "VALID", "shap": "VALID", "lime": "VALID"},
        lung_mask_source="r231",
        model_probability=0.91,
        config=_default_policy(),
    )
    assert decision.policy_status == "REVIEW_REQUIRED"
    assert decision.review_required is True
    rule_ids = {r["rule_id"] for r in decision.triggered_rules}
    assert "POL-ECI-LOW" in rule_ids
    assert "POL-CORNER-HIGH" in rule_ids


def test_policy_no_additional_flag():
    decision = evaluate_policy(
        eci_score=0.78,
        mean_iou=0.80,
        lung_overlap=0.82,
        corner_penalty=0.05,
        method_status={"gradcam": "VALID", "ig": "VALID", "shap": "VALID", "lime": "VALID"},
        lung_mask_source="r231",
        model_probability=0.88,
        config=_default_policy(),
    )
    assert decision.policy_status == "NO_ADDITIONAL_FLAG"
    assert decision.review_required is False


def test_policy_non_finite_and_missing_xai():
    invalid_dec = evaluate_policy(
        eci_score=float("nan"),
        mean_iou=0.2,
        lung_overlap=0.2,
        corner_penalty=0.1,
        method_status={"gradcam": "INVALID_NON_FINITE", "ig": "VALID", "shap": "VALID", "lime": "VALID"},
        lung_mask_source="r231",
        model_probability=0.5,
        config=_default_policy(),
    )
    assert invalid_dec.policy_status == "ANALYSIS_INVALID"
    assert invalid_dec.review_required is True

    missing_dec = evaluate_policy(
        eci_score=0.65,
        mean_iou=0.5,
        lung_overlap=0.6,
        corner_penalty=0.05,
        method_status={"gradcam": "VALID", "ig": "VALID", "shap": "VALID"},
        lung_mask_source="r231",
        model_probability=0.8,
        config=_default_policy(),
    )
    assert missing_dec.policy_status == "INSUFFICIENT_EVIDENCE"
    assert missing_dec.review_required is True


def test_llm_disabled_deterministic_fallback():
    res = generate_evidence_summary(
        _sample_evidence(),
        llm_enabled=False,
        provider="",
        base_url="",
        model_name="",
        api_key="",
    )
    assert res.status == "DISABLED_FALLBACK"
    assert res.fallback_used is True
    assert "executive_audit_note" in res.payload


def test_llm_mocked_validation_and_circuit_breaker():
    class _FakeResp:
        def __init__(self, text: str):
            self.choices = [SimpleNamespace(message=SimpleNamespace(content=text))]

    # 1. Valid mocked JSON matching stored metrics
    def _ok_factory(**kwargs):
        class _C:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kw):
                        return _FakeResp(
                            '{"executive_audit_note":"Model estimated PNEUMONIA at 84.4% probability under REVIEW_REQUIRED.",'
                            '"consensus_observation":"Measured ECI 0.0333 and mean IoU 0.1595 across four XAI maps.",'
                            '"shortcut_risk_observation":"Corner penalty 0.4948 indicates elevated border attention.",'
                            '"recommended_review_focus":"Inspect corner regions versus pulmonary fields during human review."}'
                        )
        return _C()

    ok_res = generate_evidence_summary(
        _sample_evidence(),
        llm_enabled=True,
        provider="groq",
        base_url="",
        model_name="mock-model",
        api_key="test-key",
        breaker=CircuitBreaker(),
        client_factory=_ok_factory,
    )
    assert ok_res.status == "SUCCEEDED"
    assert ok_res.fallback_used is False

    # 2. Forbidden medical treatment claim rejected
    def _bad_claim_factory(**kwargs):
        class _C:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kw):
                        return _FakeResp(
                            '{"executive_audit_note":"Confirmed diagnosis of pneumonia; prescribe antibiotics now.",'
                            '"consensus_observation":"Measured ECI 0.0333.",'
                            '"shortcut_risk_observation":"Corner penalty 0.4948.",'
                            '"recommended_review_focus":"Start treatment immediately."}'
                        )
        return _C()

    bad_claim_res = generate_evidence_summary(
        _sample_evidence(),
        llm_enabled=True,
        provider="xai",
        base_url="",
        model_name="mock-model",
        api_key="test-key",
        breaker=CircuitBreaker(),
        client_factory=_bad_claim_factory,
    )
    assert bad_claim_res.status == "VALIDATION_REJECTED_FALLBACK"
    assert bad_claim_res.fallback_used is True

    # 3. Hallucinated metric rejected
    def _bad_num_factory(**kwargs):
        class _C:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kw):
                        return _FakeResp(
                            '{"executive_audit_note":"Model achieved 0.9999 consensus confidence.",'
                            '"consensus_observation":"ECI measured 0.9100.",'
                            '"shortcut_risk_observation":"Low corner penalty 0.0100.",'
                            '"recommended_review_focus":"Approve quickly."}'
                        )
        return _C()

    bad_num_res = generate_evidence_summary(
        _sample_evidence(),
        llm_enabled=True,
        provider="groq",
        base_url="",
        model_name="mock-model",
        api_key="test-key",
        breaker=CircuitBreaker(),
        client_factory=_bad_num_factory,
    )
    assert bad_num_res.status == "VALIDATION_REJECTED_FALLBACK"
    assert bad_num_res.error_code.startswith("UNSUPPORTED_METRIC")

    # 4. Timeout opens circuit breaker after 3 failures
    breaker = CircuitBreaker(failure_threshold=3, recovery_seconds=60)

    def _timeout_factory(**kwargs):
        class _C:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kw):
                        raise TimeoutError("Request timed out")
        return _C()

    for _ in range(3):
        out = generate_evidence_summary(
            _sample_evidence(),
            llm_enabled=True,
            provider="groq",
            base_url="",
            model_name="mock-model",
            api_key="test-key",
            breaker=breaker,
            client_factory=_timeout_factory,
        )
        assert out.status == "PROVIDER_ERROR_FALLBACK"

    assert breaker.state == "OPEN"
    circuit_open_res = generate_evidence_summary(
        _sample_evidence(),
        llm_enabled=True,
        provider="groq",
        base_url="",
        model_name="mock-model",
        api_key="test-key",
        breaker=breaker,
        client_factory=_ok_factory,
    )
    assert circuit_open_res.status == "CIRCUIT_OPEN_FALLBACK"


def test_cache_key_isolation_and_security_helpers():
    org_a, org_b = uuid.uuid4(), uuid.uuid4()
    pol_id = uuid.uuid4()
    xai_h = compute_xai_config_hash(True, ("gradcam", "ig", "shap", "lime"), "v2")
    k_a = build_analysis_cache_key(
        organization_id=org_a,
        image_sha256="abc",
        model_checkpoint_sha256="m1",
        preprocessing_version="clahe_v1",
        xai_config_hash=xai_h,
        eci_version="v2",
        policy_version_id=pol_id,
    )
    k_b = build_analysis_cache_key(
        organization_id=org_b,
        image_sha256="abc",
        model_checkpoint_sha256="m1",
        preprocessing_version="clahe_v1",
        xai_config_hash=xai_h,
        eci_version="v2",
        policy_version_id=pol_id,
    )
    k_model2 = build_analysis_cache_key(
        organization_id=org_a,
        image_sha256="abc",
        model_checkpoint_sha256="m2",
        preprocessing_version="clahe_v1",
        xai_config_hash=xai_h,
        eci_version="v2",
        policy_version_id=pol_id,
    )
    assert k_a != k_b
    assert k_a != k_model2

    assert normalize_phone("9000000101", "IN") == "+919000000101"
    with pytest.raises(ValueError):
        normalize_phone("12345")

    pw_hash = hash_password("SecurePass#99")
    assert verify_password("SecurePass#99", pw_hash) is True
    assert verify_password("WrongPass", pw_hash) is False
    assert ".." not in sanitize_filename("../../etc/passwd")
