"""Provider-independent optional LLM Evidence Adapter with strict validation, circuit breaker, and deterministic fallback."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field, ValidationError


FORBIDDEN_MEDICAL_TERMS = (
    "prescribe",
    "antibiotic",
    "amoxicillin",
    "azithromycin",
    "dosage",
    "start treatment",
    "treatment plan",
    "medication",
    "medically safe",
    "clinically safe",
    "fda approved",
    "confirmed diagnosis of",
    "patient is cured",
)


class LlmEvidenceInput(BaseModel):
    """Strictly anonymized numerical research evidence — zero PII, zero images, zero filenames."""

    predicted_label: str
    model_probability: float
    eci_score: float | None
    mean_iou: float | None
    lung_overlap: float | None
    corner_penalty: float | None
    lung_mask_source: str
    policy_status: str
    triggered_rule_ids: list[str]
    method_status: dict[str, str]
    model_version_tag: str
    policy_version_label: str


class LlmAuditOutput(BaseModel):
    """Strict structured summary returned by LLM or deterministic fallback."""

    executive_audit_note: str = Field(min_length=10, max_length=600)
    consensus_observation: str = Field(min_length=10, max_length=500)
    shortcut_risk_observation: str = Field(min_length=10, max_length=500)
    recommended_review_focus: str = Field(min_length=10, max_length=400)


@dataclass
class LlmExecutionResult:
    provider: str
    model_name: str
    status: str  # SUCCEEDED | DISABLED_FALLBACK | PROVIDER_ERROR_FALLBACK | CIRCUIT_OPEN_FALLBACK | VALIDATION_REJECTED_FALLBACK
    fallback_used: bool
    payload: dict[str, Any]
    latency_ms: int
    error_code: str | None = None


class CircuitBreaker:
    """Bounded failure circuit breaker preventing cascading delays on external provider outages."""

    def __init__(self, failure_threshold: int = 3, recovery_seconds: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_seconds = recovery_seconds
        self.consecutive_failures = 0
        self.opened_until: float = 0.0

    def allow_request(self) -> bool:
        now = time.monotonic()
        if self.opened_until > now:
            return False
        return True

    def record_success(self) -> None:
        self.consecutive_failures = 0
        self.opened_until = 0.0

    def record_failure(self) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold:
            self.opened_until = time.monotonic() + self.recovery_seconds

    @property
    def state(self) -> str:
        if self.opened_until > time.monotonic():
            return "OPEN"
        if self.consecutive_failures > 0:
            return "HALF_OPEN_OR_DEGRADED"
        return "CLOSED"


_DEFAULT_BREAKER = CircuitBreaker()


def build_deterministic_summary(evidence: LlmEvidenceInput) -> LlmAuditOutput:
    """100% deterministic template summary requiring no external provider."""
    prob_pct = evidence.model_probability * 100.0
    eci_str = f"{evidence.eci_score:.4f}" if evidence.eci_score is not None else "unavailable"
    iou_str = f"{evidence.mean_iou:.4f}" if evidence.mean_iou is not None else "unavailable"
    lo_str = f"{evidence.lung_overlap:.4f}" if evidence.lung_overlap is not None else "unavailable"
    cp_str = f"{evidence.corner_penalty:.4f}" if evidence.corner_penalty is not None else "unavailable"

    rules = ", ".join(evidence.triggered_rule_ids) if evidence.triggered_rule_ids else "none"
    return LlmAuditOutput(
        executive_audit_note=(
            f"Research model ({evidence.model_version_tag}) estimated {evidence.predicted_label} "
            f"at probability {prob_pct:.1f}%. Policy {evidence.policy_version_label} returned "
            f"{evidence.policy_status} (triggered rules: {rules})."
        ),
        consensus_observation=(
            f"Multi-method explanation consensus ECI={eci_str} with mean pairwise IoU={iou_str} "
            f"and anatomical lung overlap={lo_str} (mask source: {evidence.lung_mask_source})."
        ),
        shortcut_risk_observation=(
            f"Peripheral corner attribution ratio measured {cp_str}. Elevated border energy indicates "
            f"possible non-pulmonary shortcut sensitivity requiring human inspection."
        ),
        recommended_review_focus=(
            "Compare Grad-CAM, Integrated Gradients, GradientSHAP, and LIME overlays against lung boundaries; "
            "record independent research review decision without treating ECI as diagnostic proof."
        ),
    )


def validate_llm_output_against_evidence(
    output: LlmAuditOutput,
    evidence: LlmEvidenceInput,
) -> tuple[bool, str | None]:
    """Reject forbidden medical claims and numbers fabricated outside stored metrics."""
    combined = " ".join(
        [
            output.executive_audit_note,
            output.consensus_observation,
            output.shortcut_risk_observation,
            output.recommended_review_focus,
        ]
    ).lower()

    for forbidden in FORBIDDEN_MEDICAL_TERMS:
        if forbidden in combined:
            return False, f"FORBIDDEN_CLAIM:{forbidden}"

    allowed_values = {
        round(evidence.model_probability, 2),
        round(evidence.model_probability * 100.0, 1),
        round(evidence.model_probability * 100.0, 0),
    }
    for metric in (evidence.eci_score, evidence.mean_iou, evidence.lung_overlap, evidence.corner_penalty):
        if metric is not None:
            allowed_values.add(round(metric, 2))
            allowed_values.add(round(metric, 3))
            allowed_values.add(round(metric, 4))
            allowed_values.add(round(metric * 100.0, 1))

    mentioned_decimals = re.findall(r"\b\d+\.\d+\b", combined)
    for token in mentioned_decimals:
        val = float(token)
        if not any(abs(val - allowed) <= 0.05 for allowed in allowed_values):
            return False, f"UNSUPPORTED_METRIC:{token}"

    return True, None


def _resolve_base_url(provider: str, configured_url: str) -> str:
    if configured_url.strip():
        return configured_url.strip()
    p = provider.strip().lower()
    if p == "xai":
        return "https://api.x.ai/v1"
    if p == "groq":
        return "https://api.groq.com/openai/v1"
    return ""


def generate_evidence_summary(
    evidence: LlmEvidenceInput,
    *,
    llm_enabled: bool,
    provider: str,
    base_url: str,
    model_name: str,
    api_key: str,
    timeout_seconds: int = 10,
    max_tokens: int = 350,
    breaker: CircuitBreaker | None = None,
    client_factory: Any = None,
) -> LlmExecutionResult:
    """
    Produce validated audit summary from numerical evidence with deterministic fallback.
    Disabled by default and resilient to timeouts, rate limits, auth errors, and invalid JSON.
    """
    active_breaker = breaker or _DEFAULT_BREAKER
    fallback_payload = build_deterministic_summary(evidence).model_dump()

    if not llm_enabled or not api_key.strip() or not model_name.strip():
        return LlmExecutionResult(
            provider=provider or "deterministic",
            model_name=model_name or "template-v1",
            status="DISABLED_FALLBACK",
            fallback_used=True,
            payload=fallback_payload,
            latency_ms=0,
        )

    if not active_breaker.allow_request():
        return LlmExecutionResult(
            provider=provider or "configured",
            model_name=model_name,
            status="CIRCUIT_OPEN_FALLBACK",
            fallback_used=True,
            payload=fallback_payload,
            latency_ms=0,
            error_code="CIRCUIT_OPEN",
        )

    resolved_url = _resolve_base_url(provider, base_url)
    if not resolved_url:
        return LlmExecutionResult(
            provider=provider or "unknown",
            model_name=model_name,
            status="PROVIDER_ERROR_FALLBACK",
            fallback_used=True,
            payload=fallback_payload,
            latency_ms=0,
            error_code="MISSING_BASE_URL",
        )

    system_prompt = (
        "You are an explainable AI audit summarizer for medical imaging research. "
        "Convert ONLY the provided numerical JSON evidence into a concise JSON object with keys: "
        "executive_audit_note, consensus_observation, shortcut_risk_observation, recommended_review_focus. "
        "STRICT RULES: Do NOT diagnose patients, recommend treatment/medication, claim medical safety, "
        "or invent any metric values not present in the input JSON."
    )
    user_prompt = json.dumps(evidence.model_dump(), sort_keys=True)

    started = time.perf_counter()
    last_error = "UNKNOWN_ERROR"

    for attempt in range(2):
        try:
            if client_factory is not None:
                client = client_factory(api_key=api_key, base_url=resolved_url, timeout=timeout_seconds)
            else:
                from openai import OpenAI
                client = OpenAI(api_key=api_key, base_url=resolved_url, timeout=float(timeout_seconds))

            resp = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.0,
                max_tokens=max_tokens,
            )
            raw_text = (resp.choices[0].message.content or "").strip()
            # Extract JSON block if fenced
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.DOTALL).strip()

            parsed = LlmAuditOutput.model_validate_json(raw_text)
            valid, reason = validate_llm_output_against_evidence(parsed, evidence)
            latency_ms = int((time.perf_counter() - started) * 1000)
            if not valid:
                return LlmExecutionResult(
                    provider=provider,
                    model_name=model_name,
                    status="VALIDATION_REJECTED_FALLBACK",
                    fallback_used=True,
                    payload=fallback_payload,
                    latency_ms=latency_ms,
                    error_code=reason,
                )

            active_breaker.record_success()
            return LlmExecutionResult(
                provider=provider,
                model_name=model_name,
                status="SUCCEEDED",
                fallback_used=False,
                payload=parsed.model_dump(),
                latency_ms=latency_ms,
            )
        except (ValidationError, json.JSONDecodeError):
            latency_ms = int((time.perf_counter() - started) * 1000)
            return LlmExecutionResult(
                provider=provider,
                model_name=model_name,
                status="VALIDATION_REJECTED_FALLBACK",
                fallback_used=True,
                payload=fallback_payload,
                latency_ms=latency_ms,
                error_code="INVALID_JSON_SCHEMA",
            )
        except Exception as exc:
            msg = str(exc).lower()
            if "401" in msg or "403" in msg or "authentication" in msg or "invalid api key" in msg:
                last_error = "AUTH_ERROR"
                active_breaker.record_failure()
                break
            if "429" in msg or "rate limit" in msg:
                last_error = "RATE_LIMITED"
            elif "timeout" in msg or "timed out" in msg:
                last_error = "TIMEOUT"
            else:
                last_error = "PROVIDER_UNAVAILABLE"

            if attempt == 0:
                time.sleep(0.25)
                continue
            active_breaker.record_failure()

    latency_ms = int((time.perf_counter() - started) * 1000)
    return LlmExecutionResult(
        provider=provider,
        model_name=model_name,
        status="PROVIDER_ERROR_FALLBACK",
        fallback_used=True,
        payload=fallback_payload,
        latency_ms=latency_ms,
        error_code=last_error,
    )
