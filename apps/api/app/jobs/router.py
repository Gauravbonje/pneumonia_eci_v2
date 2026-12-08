"""Job tracking, retry/cancel controls, and authenticated SSE event streaming with Last-Event-ID replay."""

from __future__ import annotations

import asyncio
import json
import uuid
from datetime import datetime, timedelta, timezone

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.auth.router import AuthContext, get_current_auth, require_roles_with_csrf
from apps.api.app.core.errors import DomainError
from apps.api.app.jobs.outbox import dispatch_pending_outbox
from platform_shared.config import get_settings
from platform_shared.database import get_db, get_session_factory
from platform_shared.models import JobEvent, OutboxEvent, ProcessingJob

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])

TERMINAL_JOB_STATUSES = {"COMPLETED", "FAILED", "CANCELLED"}


def _serialize_job(job: ProcessingJob) -> dict:
    progress_pct = int(round((job.stages_completed / max(1, job.stages_total)) * 100))
    return {
        "id": str(job.id),
        "scan_id": str(job.scan_id),
        "status": job.status,
        "current_stage": job.current_stage,
        "stages_completed": job.stages_completed,
        "stages_total": job.stages_total,
        "stage_progress_pct": progress_pct,
        "fast_mode": job.fast_mode,
        "cache_hit": job.cache_hit,
        "attempt_count": job.attempt_count,
        "max_attempts": job.max_attempts,
        "worker_id": job.worker_id,
        "failure_code": job.failure_code,
        "failure_detail": job.failure_detail,
        "created_at": job.created_at.isoformat(),
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


@router.get("")
def list_jobs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    status: str | None = Query(default=None),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
):
    stmt = select(ProcessingJob).where(ProcessingJob.organization_id == auth.organization.id)
    if auth.role == "operator":
        stmt = stmt.where(ProcessingJob.created_by_user_id == auth.user.id)
    if status:
        stmt = stmt.where(ProcessingJob.status == status)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    jobs = list(db.scalars(stmt.order_by(ProcessingJob.created_at.desc()).limit(limit).offset(offset)))
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [_serialize_job(j) for j in jobs],
    }


@router.get("/{job_id}")
def get_job(job_id: uuid.UUID, auth: AuthContext = Depends(get_current_auth), db: Session = Depends(get_db)):
    job = db.scalar(
        select(ProcessingJob).where(ProcessingJob.id == job_id, ProcessingJob.organization_id == auth.organization.id)
    )
    if job is None:
        raise DomainError(404, "JOB_NOT_FOUND", "Processing job not found.")

    events = list(
        db.scalars(
            select(JobEvent)
            .where(JobEvent.job_id == job.id, JobEvent.organization_id == auth.organization.id)
            .order_by(JobEvent.seq.asc())
        )
    )
    data = _serialize_job(job)
    data["events"] = [
        {
            "id": ev.id,
            "seq": ev.seq,
            "event_type": ev.event_type,
            "stage": ev.stage,
            "status": ev.status,
            "payload": ev.payload,
            "created_at": ev.created_at.isoformat(),
        }
        for ev in events
    ]
    return data


@router.post("/{job_id}/retry")
def retry_job(
    job_id: uuid.UUID,
    request: Request,
    auth: AuthContext = Depends(require_roles_with_csrf("operator", "reviewer", "admin")),
    db: Session = Depends(get_db),
):
    job = db.scalar(
        select(ProcessingJob)
        .where(ProcessingJob.id == job_id, ProcessingJob.organization_id == auth.organization.id)
        .with_for_update()
    )
    if job is None:
        raise DomainError(404, "JOB_NOT_FOUND", "Processing job not found.")
    if job.status not in {"FAILED", "CANCELLED"}:
        raise DomainError(409, "INVALID_JOB_TRANSITION", f"Cannot retry job in status {job.status}.")

    next_seq = (
        db.scalar(select(func.coalesce(func.max(JobEvent.seq), 0)).where(JobEvent.job_id == job.id)) or 0
    ) + 1
    job.status = "QUEUED"
    job.current_stage = "RETRY_QUEUED"
    job.failure_code = None
    job.failure_detail = None
    job.completed_at = None
    job.lease_expires_at = None

    db.add(
        JobEvent(
            job_id=job.id,
            organization_id=auth.organization.id,
            seq=next_seq,
            event_type="JOB_RETRY_QUEUED",
            stage="RETRY_QUEUED",
            status="QUEUED",
            payload={},
        )
    )
    db.add(
        OutboxEvent(
            aggregate_type="processing_job",
            aggregate_id=job.id,
            event_type="JOB_ENQUEUE_REQUESTED",
            payload={"job_id": str(job.id), "correlation_id": job.correlation_id},
            next_retry_at=datetime.now(timezone.utc) - timedelta(seconds=1),
        )
    )
    record_audit_event(
        db,
        action="JOB_RETRIED",
        resource_type="processing_job",
        resource_id=str(job.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    dispatch_pending_outbox(db, batch_size=5)
    return _serialize_job(job)


@router.post("/{job_id}/cancel")
def cancel_job(
    job_id: uuid.UUID,
    request: Request,
    auth: AuthContext = Depends(require_roles_with_csrf("operator", "admin")),
    db: Session = Depends(get_db),
):
    job = db.scalar(
        select(ProcessingJob)
        .where(ProcessingJob.id == job_id, ProcessingJob.organization_id == auth.organization.id)
        .with_for_update()
    )
    if job is None:
        raise DomainError(404, "JOB_NOT_FOUND", "Processing job not found.")
    if job.status not in {"QUEUED", "RETRY_WAIT"}:
        raise DomainError(409, "INVALID_JOB_TRANSITION", f"Cannot cancel job in status {job.status}.")

    next_seq = (
        db.scalar(select(func.coalesce(func.max(JobEvent.seq), 0)).where(JobEvent.job_id == job.id)) or 0
    ) + 1
    job.status = "CANCELLED"
    job.current_stage = "CANCELLED"
    job.completed_at = datetime.now(timezone.utc)
    db.add(
        JobEvent(
            job_id=job.id,
            organization_id=auth.organization.id,
            seq=next_seq,
            event_type="JOB_CANCELLED",
            stage="CANCELLED",
            status="CANCELLED",
            payload={},
        )
    )
    record_audit_event(
        db,
        action="JOB_CANCELLED",
        resource_type="processing_job",
        resource_id=str(job.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    return _serialize_job(job)


def _format_sse(event_id: int, event_name: str, data: dict) -> str:
    return f"id: {event_id}\nevent: {event_name}\ndata: {json.dumps(data)}\n\n"


@router.get("/{job_id}/events")
async def stream_job_events(
    job_id: uuid.UUID,
    request: Request,
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
    since_seq: int = Query(default=0, ge=0),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
):
    job = db.scalar(
        select(ProcessingJob).where(ProcessingJob.id == job_id, ProcessingJob.organization_id == auth.organization.id)
    )
    if job is None:
        raise DomainError(404, "JOB_NOT_FOUND", "Processing job not found.")

    start_after_seq = since_seq
    if last_event_id and last_event_id.isdigit():
        start_after_seq = max(start_after_seq, int(last_event_id))

    settings = get_settings()
    org_id = auth.organization.id

    async def event_generator():
        last_sent_seq = start_after_seq
        factory = get_session_factory()
        pubsub = None
        redis_client = None
        try:
            redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
            pubsub = redis_client.pubsub()
            await pubsub.subscribe(f"job_events:{job_id}")
        except Exception:
            pubsub = None

        try:
            heartbeat_counter = 0
            while True:
                if await request.is_disconnected():
                    break

                with factory() as poll_db:
                    missed = list(
                        poll_db.scalars(
                            select(JobEvent)
                            .where(
                                JobEvent.job_id == job_id,
                                JobEvent.organization_id == org_id,
                                JobEvent.seq > last_sent_seq,
                            )
                            .order_by(JobEvent.seq.asc())
                        )
                    )
                    current_job = poll_db.scalar(
                        select(ProcessingJob).where(ProcessingJob.id == job_id, ProcessingJob.organization_id == org_id)
                    )

                for ev in missed:
                    payload = {
                        "seq": ev.seq,
                        "event_type": ev.event_type,
                        "stage": ev.stage,
                        "status": ev.status,
                        "stages_completed": current_job.stages_completed if current_job else 0,
                        "stages_total": current_job.stages_total if current_job else 8,
                        "payload": ev.payload,
                        "created_at": ev.created_at.isoformat(),
                    }
                    yield _format_sse(ev.seq, ev.event_type, payload)
                    last_sent_seq = ev.seq

                if current_job and current_job.status in TERMINAL_JOB_STATUSES:
                    yield _format_sse(
                        last_sent_seq,
                        "STREAM_END",
                        {"status": current_job.status, "job_id": str(job_id)},
                    )
                    break

                if pubsub is not None:
                    try:
                        await pubsub.get_message(ignore_subscribe_messages=True, timeout=0.8)
                    except Exception:
                        await asyncio.sleep(0.8)
                else:
                    await asyncio.sleep(0.8)

                heartbeat_counter += 1
                if heartbeat_counter % 10 == 0:
                    yield ": heartbeat\n\n"
        finally:
            if pubsub is not None:
                try:
                    await pubsub.unsubscribe(f"job_events:{job_id}")
                    await pubsub.aclose()
                except Exception:
                    pass
            if redis_client is not None:
                try:
                    await redis_client.aclose()
                except Exception:
                    pass

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
