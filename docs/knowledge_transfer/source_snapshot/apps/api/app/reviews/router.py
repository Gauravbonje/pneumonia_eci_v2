"""Human research review workflow with separation of duties and optimistic concurrency control."""

from __future__ import annotations

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.auth.router import AuthContext, require_roles, require_roles_with_csrf
from apps.api.app.core.errors import DomainError
from platform_shared.database import get_db
from platform_shared.models import AnalysisResult, ReviewRecord, Scan, User

router = APIRouter(prefix="/api/v1", tags=["reviews"])


class SubmitReviewRequest(BaseModel):
    decision: Literal[
        "AGREE_WITH_MODEL_OUTPUT",
        "DISAGREE_WITH_MODEL_OUTPUT",
        "EXPLANATION_UNRELIABLE",
        "REANALYSIS_REQUESTED",
    ]
    explanation_quality: Literal["ADEQUATE", "PARTIAL", "MISLEADING_OR_SHORTCUT", "INSUFFICIENT"]
    notes: str = Field(min_length=5, max_length=2000)
    expected_version: int = Field(ge=1)


@router.get("/reviews")
def list_review_queue(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    status: str | None = Query(default=None),
    auth: AuthContext = Depends(require_roles("reviewer", "admin")),
    db: Session = Depends(get_db),
):
    stmt = select(Scan).where(Scan.organization_id == auth.organization.id)
    if status:
        stmt = stmt.where(Scan.review_status == status)
    else:
        stmt = stmt.where(Scan.review_status != "NOT_REQUESTED")

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    priority_order = case(
        (Scan.review_status == "PENDING_REVIEW", 1),
        (Scan.review_status == "REOPENED", 2),
        (Scan.review_status == "IN_REVIEW", 3),
        (Scan.review_status == "REVIEWED", 4),
        else_=5,
    )
    scans = list(db.scalars(stmt.order_by(priority_order.asc(), Scan.created_at.desc()).limit(limit).offset(offset)))

    scan_ids = [s.id for s in scans]
    analyses_by_scan: dict[uuid.UUID, AnalysisResult] = {}
    if scan_ids:
        for a in db.scalars(
            select(AnalysisResult)
            .where(AnalysisResult.scan_id.in_(scan_ids), AnalysisResult.organization_id == auth.organization.id)
            .order_by(AnalysisResult.created_at.desc())
        ):
            if a.scan_id not in analyses_by_scan:
                analyses_by_scan[a.scan_id] = a

    items = []
    for s in scans:
        a = analyses_by_scan.get(s.id)
        items.append(
            {
                "scan_id": str(s.id),
                "filename": s.original_filename_sanitized,
                "review_status": s.review_status,
                "review_version": s.review_version,
                "created_at": s.created_at.isoformat(),
                "analysis": {
                    "analysis_id": str(a.id),
                    "predicted_label": a.predicted_label,
                    "model_probability": a.model_probability,
                    "eci_score": a.eci_score,
                    "corner_penalty": a.corner_penalty,
                    "lung_overlap": a.lung_overlap,
                    "policy_status": a.policy_status,
                }
                if a
                else None,
            }
        )
    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/reviews/{scan_id}")
def get_review_detail(
    scan_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("reviewer", "admin")),
    db: Session = Depends(get_db),
):
    scan = db.scalar(select(Scan).where(Scan.id == scan_id, Scan.organization_id == auth.organization.id))
    if scan is None:
        raise DomainError(404, "SCAN_NOT_FOUND", "Scan not found.")

    rows = db.execute(
        select(ReviewRecord, User.full_name)
        .join(User, User.id == ReviewRecord.reviewer_user_id)
        .where(ReviewRecord.scan_id == scan.id, ReviewRecord.organization_id == auth.organization.id)
        .order_by(ReviewRecord.created_at.desc())
    ).all()

    return {
        "scan_id": str(scan.id),
        "filename": scan.original_filename_sanitized,
        "review_status": scan.review_status,
        "review_version": scan.review_version,
        "history": [
            {
                "id": str(r.id),
                "reviewer_name": reviewer_name,
                "decision": r.decision,
                "explanation_quality": r.explanation_quality,
                "notes": r.notes,
                "review_version_snapshot": r.review_version_snapshot,
                "created_at": r.created_at.isoformat(),
            }
            for r, reviewer_name in rows
        ],
    }


@router.post("/scans/{scan_id}/reviews", status_code=201)
def submit_review(
    scan_id: uuid.UUID,
    payload: SubmitReviewRequest,
    request: Request,
    auth: AuthContext = Depends(require_roles_with_csrf("reviewer")),
    db: Session = Depends(get_db),
):
    scan = db.scalar(
        select(Scan)
        .where(Scan.id == scan_id, Scan.organization_id == auth.organization.id)
        .with_for_update()
    )
    if scan is None:
        raise DomainError(404, "SCAN_NOT_FOUND", "Scan not found.")

    if scan.review_version != payload.expected_version:
        raise DomainError(
            409,
            "REVIEW_VERSION_CONFLICT",
            "Review state changed concurrently. Reload the scan and verify current review state.",
        )

    latest_analysis = db.scalar(
        select(AnalysisResult)
        .where(AnalysisResult.scan_id == scan.id, AnalysisResult.organization_id == auth.organization.id)
        .order_by(AnalysisResult.created_at.desc())
    )
    if latest_analysis is None:
        raise DomainError(409, "ANALYSIS_REQUIRED_FOR_REVIEW", "Cannot submit review before analysis finishes.")

    if scan.review_status not in {"PENDING_REVIEW", "IN_REVIEW", "REOPENED", "REVIEWED", "NOT_REQUESTED"}:
        raise DomainError(409, "INVALID_REVIEW_TRANSITION", f"Invalid review transition from {scan.review_status}.")

    next_status = "REOPENED" if payload.decision == "REANALYSIS_REQUESTED" else "REVIEWED"
    record = ReviewRecord(
        organization_id=auth.organization.id,
        scan_id=scan.id,
        analysis_result_id=latest_analysis.id,
        reviewer_user_id=auth.user.id,
        decision=payload.decision,
        explanation_quality=payload.explanation_quality,
        notes=payload.notes.strip(),
        review_version_snapshot=scan.review_version,
    )
    scan.review_status = next_status
    scan.review_version += 1

    db.add(record)
    db.flush()

    record_audit_event(
        db,
        action="REVIEW_SUBMITTED",
        resource_type="review_record",
        resource_id=str(record.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
        details={
            "scan_id": str(scan.id),
            "decision": payload.decision,
            "new_review_status": next_status,
            "new_review_version": scan.review_version,
        },
    )
    db.commit()

    return {
        "review_id": str(record.id),
        "scan_id": str(scan.id),
        "review_status": scan.review_status,
        "review_version": scan.review_version,
        "decision": record.decision,
        "explanation_quality": record.explanation_quality,
        "created_at": record.created_at.isoformat(),
    }
