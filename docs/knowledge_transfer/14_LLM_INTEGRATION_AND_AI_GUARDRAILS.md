# 14 — Optional LLM Integration & AI Guardrails

Authoritative Source: `platform_shared/llm_adapter.py` & `platform_shared/config.py`.

## 1. Design Principle & Current Provider Status
- **Not a Chatbot / Not Multi-Agent:** The system does **not** implement conversational chat or autonomous tool-calling agents in production code. The LLM is strictly a single-pass, optional evidence narrator disabled by default (`LLM_ENABLED=false`, ₹0 cost).
- **Provider Interface:** Uses the OpenAI Python SDK (`openai>=1.55`) configured dynamically via `.env`:
  - `xai` -> defaults `base_url="https://api.x.ai/v1"`
  - `groq` -> defaults `base_url="https://api.groq.com/openai/v1"`
  - Custom compatible URL via `LLM_BASE_URL`
- **Live Verification Status:** **Mocked tests VERIFIED; Live external API key call PENDING USER ACTION.** Zero live API calls have been run without a user-supplied key.

## 2. Privacy Boundary (What Is Intentionally Excluded)
`LlmEvidenceInput` (`platform_shared/llm_adapter.py:29-42`) permits **only 12 sanitized numerical/status fields**:
- `predicted_label`, `model_probability`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, `lung_mask_source`, `policy_status`, `triggered_rule_ids`, `method_status`, `model_version_tag`, `policy_version_label`.
- **Intentionally Excluded:** Raw X-ray images, heatmaps, patient filenames, phone numbers, user names, organization names, reviewer notes.

## 3. Guardrails, Validation & Circuit Breaker
1. **Strict Output Schema (`LlmAuditOutput`):** Requires exactly 4 bounded strings (`executive_audit_note`, `consensus_observation`, `shortcut_risk_observation`, `recommended_review_focus`). Non-JSON or schema violations immediately trigger `VALIDATION_REJECTED_FALLBACK`.
2. **Forbidden Claim & Numeric Consistency Guardrail (`validate_llm_output_against_evidence`, lines 105–137):**
   - Rejects any output containing medical/treatment advice keywords (`prescribe`, `antibiotic`, `amoxicillin`, `dosage`, `start treatment`, `medically safe`, `fda approved`, `confirmed diagnosis of`, etc.).
   - Extracts all decimal numbers (`\b\d+\.\d+\b`) and verifies each matches a stored metric (`model_probability`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, or percentage equivalent) within `±0.05`. Unmatched invented metrics trigger `UNSUPPORTED_METRIC` rejection!
3. **Reliability & Circuit Breaker (`CircuitBreaker`, lines 55–80):**
   - Timeout default: `10s`, max tokens `350`, `temperature=0.0`.
   - At most 1 transient retry (`0.25s` wait); **0 retries on `401/403` auth errors**.
   - Opens after **`3` consecutive failures** (`CIRCUIT_OPEN` cooldown `60s`), immediately serving `build_deterministic_summary(evidence)` (`CIRCUIT_OPEN_FALLBACK`).
   - Tested comprehensively with mocked clients in `tests/platform/unit/test_policy_and_llm.py:test_llm_mocked_validation_and_circuit_breaker`.

## 4. Safe Optional Activation Instructions
To enable later without code changes, set in `.env`:
```env
LLM_ENABLED=true
LLM_PROVIDER=groq        # or xai
LLM_MODEL=<provider-model-id>
LLM_API_KEY=<REDACTED>
```
Restart stack via `bash scripts/stop_local.sh && bash scripts/start_local.sh`.
