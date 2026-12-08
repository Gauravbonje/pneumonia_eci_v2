"""Scan upload (with idempotency, backpressure, private storage) and analysis/artifact retrieval."""

from __future__ import annotations

import hashlib
import json
import shutil
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, Form, Header, Query, Request, Response, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.auth.router import AuthContext, get_current_auth, require_roles_with_csrf
from apps.api.app.core.errors import DomainError
from apps.api.app.core.logging_config import correlation_id_var
from apps.api.app.jobs.outbox import dispatch_pending_outbox
from platform_shared.cache_keys import build_analysis_cache_key, compute_xai_config_hash
from platform_shared.config import get_settings
from platform_shared.database import get_db
from platform_shared.models import (
    AnalysisResult,
    IdempotencyKey,
    JobEvent,
    LlmRun,
    ModelVersion,
    OutboxEvent,
    PolicyVersion,
    ProcessingJob,
    ReviewRecord,
    Scan,
    XaiArtifact,
)
from platform_shared.storage import LocalPrivateStorage, UploadValidationError

router = APIRouter(prefix="/api/v1", tags=["scans"])


def _get_storage() -> LocalPrivateStorage:
    return LocalPrivateStorage(get_settings().storage_root)


def _check_disk_headroom() -> None:
    settings = get_settings()
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    usage = shutil.disk_usage(settings.storage_root)
    free_gb = usage.free / (1024**3)
    if free_gb < settings.min_free_disk_gb:
        raise DomainError(
            507,
            "LOW_DISK_SPACE",
            f"Server disk headroom below safe floor ({free_gb:.2f} GiB free).",
        )


@router.post("/scans", status_code=202)
async def upload_scan(
    request: Request,
    file: UploadFile = File(...),
    fast_mode: bool = Form(default=True),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    auth: AuthContext = Depends(require_roles_with_csrf("operator", "reviewer", "admin")),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    _check_disk_headroom()

    # Read bounded bytes safely (max_upload_bytes + 1 byte sentinel)
    raw_bytes = await file.read(settings.max_upload_bytes + 1)
    if len(raw_bytes) > settings.max_upload_bytes:
        raise DomainError(
            413,
            "FILE_TOO_LARGE",
            f"File exceeds maximum upload size ({settings.max_upload_bytes // (1024 * 1024)} MB).",
        )

    payload_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    req_fingerprint = hashlib.sha256(
        json.dumps({"sha256": payload_sha256, "fast_mode": fast_mode}, sort_keys=True).encode("utf-8")
    ).hexdigest()

    if idempotency_key:
        if len(idempotency_key) > 128:
            raise DomainError(400, "INVALID_IDEMPOTENCY_KEY", "Idempotency-Key exceeds 128 characters.")
        existing_idemp = db.scalar(
            select(IdempotencyKey).where(
                IdempotencyKey.organization_id == auth.organization.id,
                IdempotencyKey.user_id == auth.user.id,
                IdempotencyKey.operation == "POST:/api/v1/scans",
                IdempotencyKey.key == idempotency_key,
            )
        )
        if existing_idemp is not None:
            if existing_idemp.request_fingerprint != req_fingerprint:
                raise DomainError(
                    409,
                    "IDEMPOTENCY_CONFLICT",
                    "Idempotency-Key was reused with a different request payload.",
                )
            return JSONResponse(status_code=existing_idemp.response_status, content=existing_idemp.response_body)

    # Backpressure check: bounded active jobs per organization
    active_count = db.scalar(
        select(func.count(ProcessingJob.id)).where(
            ProcessingJob.organization_id == auth.organization.id,
            ProcessingJob.status.in_(["QUEUED", "PROCESSING", "RETRY_WAIT"]),
        )
    ) or 0
    if active_count >= settings.max_active_jobs_per_org:
        raise DomainError(
            429,
            "QUEUE_CAPACITY_EXCEEDED",
            "Organization active job limit reached. Retry after running jobs complete.",
            headers={"Retry-After": "10"},
        )

    storage = _get_storage()
    used_bytes = storage.org_storage_usage_bytes(auth.organization.id)
    if used_bytes + len(raw_bytes) > auth.organization.storage_quota_bytes:
        raise DomainError(507, "ORG_STORAGE_QUOTA_EXCEEDED", "Organization private storage quota exceeded.")

    try:
        stored = storage.validate_and_store_upload(
            raw_bytes,
            original_filename=file.filename or "upload.jpg",
            organization_id=auth.organization.id,
            max_bytes=settings.max_upload_bytes,
            max_pixels=settings.max_image_pixels,
        )
    except UploadValidationError as exc:
        record_audit_event(
            db,
            action="SCAN_UPLOAD_REJECTED",
            resource_type="scan",
            outcome="REJECTED",
            organization_id=auth.organization.id,
            actor_user_id=auth.user.id,
            ip_address=request.client.host if request.client else None,
            details={"code": exc.code},
        )
        db.commit()
        raise DomainError(exc.status_code, exc.code, exc.message) from exc

    active_model = db.scalar(
        select(ModelVersion).where(ModelVersion.is_active.is_(True), ModelVersion.validation_status == "VALIDATED")
    )
    if active_model is None:
        raise DomainError(503, "NO_ACTIVE_MODEL", "No validated active AI model is currently configured.")

    active_policy = db.scalar(select(PolicyVersion).where(PolicyVersion.is_active.is_(True)))
    if active_policy is None:
        raise DomainError(503, "NO_ACTIVE_POLICY", "No active reliability policy is configured.")

    xai_cfg_hash = compute_xai_config_hash(fast_mode, ("gradcam", "ig", "shap", "lime"), active_policy.eci_version)
    cache_key = build_analysis_cache_key(
        organization_id=auth.organization.id,
        image_sha256=stored.image_sha256,
        model_checkpoint_sha256=active_model.checkpoint_sha256,
        preprocessing_version=active_model.preprocessing_version,
        xai_config_hash=xai_cfg_hash,
        eci_version=active_policy.eci_version,
        policy_version_id=active_policy.id,
    )

    corr_id = correlation_id_var.get()
    scan = Scan(
        organization_id=auth.organization.id,
        uploaded_by_user_id=auth.user.id,
        storage_key=stored.storage_key,
        original_filename_sanitized=stored.sanitized_filename,
        mime_type=stored.mime_type,
        file_size_bytes=stored.file_size_bytes,
        width=stored.width,
        height=stored.height,
        image_sha256=stored.image_sha256,
        review_status="NOT_REQUESTED",
    )
    db.add(scan)
    db.flush()

    job = ProcessingJob(
        organization_id=auth.organization.id,
        scan_id=scan.id,
        created_by_user_id=auth.user.id,
        model_version_id=active_model.id,
        policy_version_id=active_policy.id,
        status="QUEUED",
        current_stage="JOB_ACCEPTED",
        stages_completed=0,
        stages_total=8,
        fast_mode=fast_mode,
        xai_config_hash=xai_cfg_hash,
        cache_key=cache_key,
        correlation_id=corr_id,
    )
    db.add(job)
    db.flush()

    job_event = JobEvent(
        job_id=job.id,
        organization_id=auth.organization.id,
        seq=1,
        event_type="JOB_ACCEPTED",
        stage="JOB_ACCEPTED",
        status="QUEUED",
        payload={"scan_id": str(scan.id), "model_version": active_model.version_tag},
    )
    outbox = OutboxEvent(
        aggregate_type="processing_job",
        aggregate_id=job.id,
        event_type="JOB_ENQUEUE_REQUESTED",
        payload={"job_id": str(job.id), "correlation_id": corr_id},
        next_retry_at=datetime.now(timezone.utc) - timedelta(seconds=1),
    )
    db.add_all([job_event, outbox])

    record_audit_event(
        db,
        action="SCAN_CREATED",
        resource_type="scan",
        resource_id=str(scan.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
        details={"job_id": str(job.id), "model_version_id": str(active_model.id)},
    )

    response_payload = {
        "scan_id": str(scan.id),
        "job_id": str(job.id),
        "status": "QUEUED",
        "status_url": f"/api/v1/jobs/{job.id}",
        "events_url": f"/api/v1/jobs/{job.id}/events",
        "model_version": f"{active_model.name}:{active_model.version_tag}",
        "policy_version": f"{active_policy.policy_key}@{active_policy.version_tag}",
    }

    if idempotency_key:
        db.add(
            IdempotencyKey(
                organization_id=auth.organization.id,
                user_id=auth.user.id,
                operation="POST:/api/v1/scans",
                key=idempotency_key,
                request_fingerprint=req_fingerprint,
                response_status=202,
                response_body=response_payload,
            )
        )

    db.commit()

    # Best-effort immediate outbox dispatch; outbox worker recovers if Redis is down
    dispatch_pending_outbox(db, batch_size=5)
    return response_payload


@router.get("/scans")
def list_scans(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    review_status: str | None = Query(default=None),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
):
    stmt = select(Scan).where(Scan.organization_id == auth.organization.id)
    if review_status:
        stmt = stmt.where(Scan.review_status == review_status)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    scans = list(db.scalars(stmt.order_by(Scan.created_at.desc()).limit(limit).offset(offset)))

    scan_ids = [s.id for s in scans]
    jobs_by_scan: dict[uuid.UUID, ProcessingJob] = {}
    if scan_ids:
        jobs = list(
            db.scalars(
                select(ProcessingJob)
                .where(ProcessingJob.scan_id.in_(scan_ids), ProcessingJob.organization_id == auth.organization.id)
                .order_by(ProcessingJob.created_at.desc())
            )
        )
        for j in jobs:
            if j.scan_id not in jobs_by_scan:
                jobs_by_scan[j.scan_id] = j

    analyses_by_scan: dict[uuid.UUID, AnalysisResult] = {}
    if scan_ids:
        analyses = list(
            db.scalars(
                select(AnalysisResult)
                .where(AnalysisResult.scan_id.in_(scan_ids), AnalysisResult.organization_id == auth.organization.id)
                .order_by(AnalysisResult.created_at.desc())
            )
        )
        for a in analyses:
            if a.scan_id not in analyses_by_scan:
                analyses_by_scan[a.scan_id] = a

    items = []
    for s in scans:
        j = jobs_by_scan.get(s.id)
        a = analyses_by_scan.get(s.id)
        items.append(
            {
                "id": str(s.id),
                "filename": s.original_filename_sanitized,
                "width": s.width,
                "height": s.height,
                "review_status": s.review_status,
                "created_at": s.created_at.isoformat(),
                "latest_job": {
                    "id": str(j.id),
                    "status": j.status,
                    "current_stage": j.current_stage,
                    "cache_hit": j.cache_hit,
                }
                if j
                else None,
                "latest_analysis": {
                    "predicted_label": a.predicted_label,
                    "model_probability": a.model_probability,
                    "eci_score": a.eci_score,
                    "policy_status": a.policy_status,
                }
                if a
                else None,
            }
        )

    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/scans/{scan_id}")
def get_scan(scan_id: uuid.UUID, auth: AuthContext = Depends(get_current_auth), db: Session = Depends(get_db)):
    scan = db.scalar(
        select(Scan).where(Scan.id == scan_id, Scan.organization_id == auth.organization.id)
    )
    if scan is None:
        raise DomainError(404, "SCAN_NOT_FOUND", "Scan not found.")

    latest_job = db.scalar(
        select(ProcessingJob)
        .where(ProcessingJob.scan_id == scan.id, ProcessingJob.organization_id == auth.organization.id)
        .order_by(ProcessingJob.created_at.desc())
    )
    reviews = list(
        db.scalars(
            select(ReviewRecord)
            .where(ReviewRecord.scan_id == scan.id, ReviewRecord.organization_id == auth.organization.id)
            .order_by(ReviewRecord.created_at.desc())
        )
    )
    return {
        "id": str(scan.id),
        "filename": scan.original_filename_sanitized,
        "mime_type": scan.mime_type,
        "file_size_bytes": scan.file_size_bytes,
        "width": scan.width,
        "height": scan.height,
        "image_sha256": scan.image_sha256,
        "review_status": scan.review_status,
        "review_version": scan.review_version,
        "raw_image_url": f"/api/v1/artifacts/scan-{scan.id}",
        "created_at": scan.created_at.isoformat(),
        "latest_job": {
            "id": str(latest_job.id),
            "status": latest_job.status,
            "current_stage": latest_job.current_stage,
            "stages_completed": latest_job.stages_completed,
            "stages_total": latest_job.stages_total,
            "cache_hit": latest_job.cache_hit,
            "failure_code": latest_job.failure_code,
            "failure_detail": latest_job.failure_detail,
        }
        if latest_job
        else None,
        "reviews": [
            {
                "id": str(r.id),
                "decision": r.decision,
                "explanation_quality": r.explanation_quality,
                "notes": r.notes,
                "created_at": r.created_at.isoformat(),
            }
            for r in reviews
        ],
    }


@router.get("/scans/{scan_id}/analysis")
def get_scan_analysis(
    scan_id: uuid.UUID, auth: AuthContext = Depends(get_current_auth), db: Session = Depends(get_db)
):
    scan = db.scalar(
        select(Scan).where(Scan.id == scan_id, Scan.organization_id == auth.organization.id)
    )
    if scan is None:
        raise DomainError(404, "SCAN_NOT_FOUND", "Scan not found.")

    analysis = db.scalar(
        select(AnalysisResult)
        .where(AnalysisResult.scan_id == scan.id, AnalysisResult.organization_id == auth.organization.id)
        .order_by(AnalysisResult.created_at.desc())
    )
    if analysis is None:
        raise DomainError(404, "ANALYSIS_NOT_READY", "Analysis has not completed for this scan.")

    model_ver = db.get(ModelVersion, analysis.model_version_id)
    policy_ver = db.get(PolicyVersion, analysis.policy_version_id)
    artifacts = list(
        db.scalars(
            select(XaiArtifact)
            .where(XaiArtifact.analysis_result_id == analysis.id, XaiArtifact.organization_id == auth.organization.id)
            .order_by(XaiArtifact.created_at.asc())
        )
    )
    llm_run = db.scalar(
        select(LlmRun)
        .where(LlmRun.analysis_result_id == analysis.id, LlmRun.organization_id == auth.organization.id)
        .order_by(LlmRun.created_at.desc())
    )

    return {
        "analysis_id": str(analysis.id),
        "scan_id": str(scan.id),
        "job_id": str(analysis.job_id),
        "predicted_label": analysis.predicted_label,
        "model_probability": analysis.model_probability,
        "device_used": analysis.device_used,
        "lung_mask_source": analysis.lung_mask_source,
        "eci_score": analysis.eci_score,
        "mean_iou": analysis.mean_iou,
        "lung_overlap": analysis.lung_overlap,
        "corner_penalty": analysis.corner_penalty,
        "agreement": analysis.agreement,
        "eci_breakdown": analysis.eci_breakdown,
        "method_runtime_ms": analysis.method_runtime_ms,
        "policy_status": analysis.policy_status,
        "triggered_rules": analysis.triggered_rules,
        "policy_explanation": analysis.policy_explanation,
        "total_runtime_ms": analysis.total_runtime_ms,
        "model_version": {
            "id": str(model_ver.id),
            "name": model_ver.name,
            "version_tag": model_ver.version_tag,
            "architecture": model_ver.architecture,
            "checkpoint_sha256": model_ver.checkpoint_sha256,
        }
        if model_ver
        else None,
        "policy_version": {
            "id": str(policy_ver.id),
            "policy_key": policy_ver.policy_key,
            "version_tag": policy_ver.version_tag,
            "eci_low_threshold": policy_ver.eci_low_threshold,
            "corner_penalty_threshold": policy_ver.corner_penalty_threshold,
        }
        if policy_ver
        else None,
        "artifacts": [
            {
                "id": str(art.id),
                "artifact_type": art.artifact_type,
                "method_name": art.method_name,
                "status": art.status,
                "runtime_ms": art.runtime_ms,
                "url": f"/api/v1/artifacts/{art.id}",
            }
            for art in artifacts
        ],
        "evidence_summary": {
            "provider": llm_run.provider,
            "model_name": llm_run.model_name,
            "status": llm_run.status,
            "fallback_used": llm_run.fallback_used,
            "latency_ms": llm_run.latency_ms,
            "payload": llm_run.summary_payload,
        }
        if llm_run
        else None,
        "governance_notice": (
            "Research governance output only. Model predictions and ECI indicators are not validated clinical diagnoses."
        ),
    }


@router.get("/artifacts/{artifact_ref}")
def get_artifact(artifact_ref: str, auth: AuthContext = Depends(get_current_auth), db: Session = Depends(get_db)):
    storage = _get_storage()
    storage_key = None
    mime_type = "image/png"

    if artifact_ref.startswith("scan-"):
        try:
            scan_uuid = uuid.UUID(artifact_ref.removeprefix("scan-"))
        except ValueError as exc:
            raise DomainError(400, "INVALID_ARTIFACT_ID", "Invalid artifact identifier.") from exc
        scan = db.scalar(
            select(Scan).where(Scan.id == scan_uuid, Scan.organization_id == auth.organization.id)
        )
        if scan is None:
            raise DomainError(404, "ARTIFACT_NOT_FOUND", "Artifact not found.")
        storage_key = scan.storage_key
        mime_type = scan.mime_type
    else:
        try:
            art_uuid = uuid.UUID(artifact_ref)
        except ValueError as exc:
            raise DomainError(400, "INVALID_ARTIFACT_ID", "Invalid artifact identifier.") from exc
        art = db.scalar(
            select(XaiArtifact).where(XaiArtifact.id == art_uuid, XaiArtifact.organization_id == auth.organization.id)
        )
        if art is None:
            raise DomainError(404, "ARTIFACT_NOT_FOUND", "Artifact not found.")
        storage_key = art.storage_key
        mime_type = art.mime_type

    try:
        data = storage.read_bytes(storage_key)
    except FileNotFoundError as exc:
        raise DomainError(404, "ARTIFACT_MISSING", "Stored artifact file not found.") from exc

    return Response(
        content=data,
        media_type=mime_type,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=300",
        },
    )
