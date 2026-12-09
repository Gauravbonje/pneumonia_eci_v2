# ECI TrustOps — Complete Knowledge Transfer Package (`00_READ_ME_FIRST.md`)

**Revision Anchored:** Branch `feature/eci-trustops-platform`, Commit `3049042` (`2026-12-09`)  
**Security Status:** Sanitized package — contains zero `.env` secrets, zero database passwords, zero API keys, zero demo login passwords, and zero private host files.

## What This Package Contains
This directory (`docs/knowledge_transfer/`) is a self-contained, evidence-verified repository intelligence transfer designed for external engineering assistants, capstone evaluators, and future maintainers without direct filesystem access to the host MacBook.

### Fast Navigation
1. **Start With Context:** `01_PROJECT_MASTER_CONTEXT.md` (identity, 5-level explanations, clinical boundaries) & `28_EXTERNAL_AI_HANDOVER.md` (rules for external AI assistants).
2. **All-in-One Single-File Knowledge Base:** `ECI_TRUSTOPS_COMPLETE_KNOWLEDGE_BASE.md` (combines full substantive details from documents `01`–`30` into one portable file).
3. **Architecture & Code:** `03_COMPLETE_CODEBASE_MAP.md` through `15_OBSERVABILITY_AND_AUDIT_SYSTEM.md`, backed by `openapi_sanitized.json` (`25` paths) and `source_snapshot/` (`104` sanitized source files).
4. **AI Research vs Product Reconciliation:** `11_AI_ML_RESEARCH_ENGINE.md` and `12_XAI_AND_ECI_MATHEMATICAL_FOUNDATIONS.md` explicitly reconcile implemented code (`eci_metrics/calculator.py`), paper formulations (`paper/main.tex`), `fast_xai` behavior (`evaluation/compare_models.py`), and `lungmask` NumPy uint8 fallback (`data_pipeline/preprocessing.py`).
5. **Verification, Benchmarks & Limitations:** `16_TESTING_AND_VERIFICATION_EVIDENCE.md`, `17_PERFORMANCE_AND_BENCHMARKS.md`, `19_BUGS_FAILURES_AND_LIMITATIONS.md`, and `30_VISUAL_EVIDENCE_INDEX.md`.
6. **Academic & Interview Deliverables:** `21_ACADEMIC_REPORT_SOURCE_MATERIAL.md`, `22_EVALUATION_PPT_SOURCE_MATERIAL.md`, `23_VIVA_AND_INTERVIEW_KNOWLEDGE_BASE.md`, `29_MACHINE_READABLE_PROJECT_CONTEXT.json`.

## Strict Honesty Classification Legend
- **VERIFIED:** Implemented and backed by observed execution/test output on branch `feature/eci-trustops-platform`.
- **IMPLEMENTED:** Source code exists, execution verification is incomplete.
- **PARTIALLY VERIFIED:** Core behavior verified, specific paths/targets remain unverified (e.g., Docker Compose validated but full container image build deferred; LLM verified via mocks, live external key pending).
- **DEFERRED / PROPOSED:** Explicitly outside current release (Medical RAG, paid WhatsApp OTP, DICOM viewer, active learning retraining).
