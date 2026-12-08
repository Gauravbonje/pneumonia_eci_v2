"""Model Registry and Versioned Policy endpoints with checkpoint SHA-256 verification."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.auth.router import AuthContext, get_current_auth, require_roles_with_csrf
from apps.api.app.core.errors import DomainError
from platform_shared.config import ROOT_DIR
from platform_shared.database import get_db
from platform_shared.models import ModelVersion, PolicyVersion

router = APIRouter(prefix="/api/v1/models", tags=["models"])


def _verify_checkpoint_sha256(relpath: str, expected_sha256: str) -> tuple[bool, str]:
    base_ckpt_dir = (ROOT_DIR / "outputs" / "checkpoints").resolve()
    target = (ROOT_DIR / relpath).resolve()
    if not target.is_relative_to(base_ckpt_dir) or not target.exists() or not target.is_file():
        return False, "Checkpoint file is missing or outside trusted checkpoint root."
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    if digest != expected_sha256:
        return False, f"Checkpoint SHA-256 mismatch (expected {expected_sha256[:12]}..., got {digest[:12]}...)."
    return True, "Checksum verified."


@router.get("")
def list_models(auth: AuthContext = Depends(get_current_auth), db: Session = Depends(get_db)):
    models = list(db.scalars(select(ModelVersion).order_by(ModelVersion.created_at.asc())))
    policies = list(db.scalars(select(PolicyVersion).order_by(PolicyVersion.created_at.asc())))
    return {
        "models": [
            {
                "id": str(m.id),
                "name": m.name,
                "version_tag": m.version_tag,
                "architecture": m.architecture,
                "checkpoint_relpath": m.checkpoint_relpath,
                "checkpoint_sha256": m.checkpoint_sha256,
                "preprocessing_version": m.preprocessing_version,
                "class_mapping": m.class_mapping,
                "training_provenance": m.training_provenance,
                "evaluation_provenance": m.evaluation_provenance,
                "validation_status": m.validation_status,
                "is_active": m.is_active,
                "activated_at": m.activated_at.isoformat() if m.activated_at else None,
            }
            for m in models
        ],
        "policies": [
            {
                "id": str(p.id),
                "policy_key": p.policy_key,
                "version_tag": p.version_tag,
                "eci_version": p.eci_version,
                "eci_low_threshold": p.eci_low_threshold,
                "eci_high_threshold": p.eci_high_threshold,
                "corner_penalty_threshold": p.corner_penalty_threshold,
                "lung_overlap_min_threshold": p.lung_overlap_min_threshold,
                "require_all_four_methods": p.require_all_four_methods,
                "threshold_basis": p.threshold_basis,
                "notes": p.notes,
                "is_active": p.is_active,
            }
            for p in policies
        ],
    }


@router.post("/{model_id}/activate")
def activate_model(
    model_id: uuid.UUID,
    request: Request,
    auth: AuthContext = Depends(require_roles_with_csrf("admin")),
    db: Session = Depends(get_db),
):
    candidate = db.scalar(select(ModelVersion).where(ModelVersion.id == model_id).with_for_update())
    if candidate is None:
        raise DomainError(404, "MODEL_NOT_FOUND", "Model version not found.")

    ok, detail = _verify_checkpoint_sha256(candidate.checkpoint_relpath, candidate.checkpoint_sha256)
    if not ok:
        candidate.validation_status = "FAILED_VALIDATION"
        record_audit_event(
            db,
            action="MODEL_ACTIVATION_REJECTED",
            resource_type="model_version",
            resource_id=str(candidate.id),
            outcome="REJECTED",
            organization_id=auth.organization.id,
            actor_user_id=auth.user.id,
            ip_address=request.client.host if request.client else None,
            details={"reason": detail},
        )
        db.commit()
        raise DomainError(422, "CHECKPOINT_VALIDATION_FAILED", detail)

    for existing in db.scalars(select(ModelVersion).where(ModelVersion.is_active.is_(True))):
        existing.is_active = False

    candidate.validation_status = "VALIDATED"
    candidate.is_active = True
    candidate.activated_at = datetime.now(timezone.utc)

    record_audit_event(
        db,
        action="MODEL_ACTIVATED",
        resource_type="model_version",
        resource_id=str(candidate.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
        details={
            "name": candidate.name,
            "version_tag": candidate.version_tag,
            "checkpoint_sha256": candidate.checkpoint_sha256,
        },
    )
    db.commit()

    return {
        "status": "activated",
        "model_id": str(candidate.id),
        "version_tag": candidate.version_tag,
        "checkpoint_sha256": candidate.checkpoint_sha256,
        "note": "Already accepted jobs remain pinned to their creation model version.",
    }
