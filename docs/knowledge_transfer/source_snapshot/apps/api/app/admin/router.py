"""Administrative user management, audit inspection, and real-time operational observability."""

from __future__ import annotations

import statistics
import uuid
from datetime import datetime, timedelta, timezone
from typing import Literal

import redis
from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from apps.api.app.audit.service import record_audit_event
from apps.api.app.auth.router import AuthContext, require_roles, require_roles_with_csrf
from apps.api.app.core.errors import DomainError
from platform_shared.config import get_settings
from platform_shared.database import get_db
from platform_shared.models import (
    AnalysisResult,
    AuditEvent,
    LlmRun,
    Membership,
    OutboxEvent,
    ProcessingJob,
    Scan,
    User,
)

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


class RoleUpdateRequest(BaseModel):
    role: Literal["operator", "reviewer", "admin"]


@router.get("/users")
def list_org_users(
    auth: AuthContext = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(User, Membership)
        .join(Membership, Membership.user_id == User.id)
        .where(Membership.organization_id == auth.organization.id)
        .order_by(User.created_at.asc())
    ).all()
    return {
        "organization_id": str(auth.organization.id),
        "items": [
            {
                "user_id": str(u.id),
                "phone_e164": u.phone_e164,
                "full_name": u.full_name,
                "role": m.role,
                "is_active": u.is_active and m.is_active,
                "created_at": u.created_at.isoformat(),
            }
            for u, m in rows
        ],
    }


@router.patch("/users/{user_id}/role")
def update_user_role(
    user_id: uuid.UUID,
    payload: RoleUpdateRequest,
    request: Request,
    auth: AuthContext = Depends(require_roles_with_csrf("admin")),
    db: Session = Depends(get_db),
):
    if user_id == auth.user.id:
        raise DomainError(400, "SELF_ROLE_CHANGE_BLOCKED", "Administrators cannot change their own role.")
    membership = db.scalar(
        select(Membership).where(
            Membership.user_id == user_id,
            Membership.organization_id == auth.organization.id,
        )
    )
    if membership is None:
        raise DomainError(404, "MEMBERSHIP_NOT_FOUND", "User membership not found in this organization.")

    old_role = membership.role
    membership.role = payload.role
    record_audit_event(
        db,
        action="USER_ROLE_UPDATED",
        resource_type="membership",
        resource_id=str(membership.id),
        organization_id=auth.organization.id,
        actor_user_id=auth.user.id,
        ip_address=request.client.host if request.client else None,
        details={"target_user_id": str(user_id), "old_role": old_role, "new_role": payload.role},
    )
    db.commit()
    return {"user_id": str(user_id), "role": membership.role}


@router.get("/audit")
def list_audit_events(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    action: str | None = Query(default=None),
    auth: AuthContext = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    stmt = select(AuditEvent).where(AuditEvent.organization_id == auth.organization.id)
    if action:
        stmt = stmt.where(AuditEvent.action == action)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    events = list(db.scalars(stmt.order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc()).limit(limit).offset(offset)))
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": e.id,
                "action": e.action,
                "resource_type": e.resource_type,
                "resource_id": e.resource_id,
                "outcome": e.outcome,
                "actor_user_id": str(e.actor_user_id) if e.actor_user_id else None,
                "correlation_id": e.correlation_id,
                "details": e.details,
                "created_at": e.created_at.isoformat(),
            }
            for e in events
        ],
    }


@router.get("/metrics")
def get_system_metrics(
    auth: AuthContext = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    org_id = auth.organization.id

    status_rows = db.execute(
        select(ProcessingJob.status, func.count(ProcessingJob.id))
        .where(ProcessingJob.organization_id == org_id)
        .group_by(ProcessingJob.status)
    ).all()
    job_counts = {row[0]: int(row[1]) for row in status_rows}

    total_scans = db.scalar(select(func.count(Scan.id)).where(Scan.organization_id == org_id)) or 0
    pending_reviews = (
        db.scalar(
            select(func.count(Scan.id)).where(
                Scan.organization_id == org_id,
                Scan.review_status.in_(["PENDING_REVIEW", "IN_REVIEW", "REOPENED"]),
            )
        )
        or 0
    )

    cache_hits = (
        db.scalar(
            select(func.count(ProcessingJob.id)).where(
                ProcessingJob.organization_id == org_id, ProcessingJob.cache_hit.is_(True)
            )
        )
        or 0
    )
    completed_count = job_counts.get("COMPLETED", 0)
    cache_hit_rate = round(cache_hits / completed_count, 4) if completed_count > 0 else 0.0

    runtimes = [
        int(v)
        for v in db.scalars(
            select(AnalysisResult.total_runtime_ms)
            .where(AnalysisResult.organization_id == org_id)
            .order_by(AnalysisResult.created_at.desc())
            .limit(200)
        )
        if v is not None
    ]
    p50_ms = int(statistics.median(runtimes)) if runtimes else None
    p95_ms = int(sorted(runtimes)[max(0, int(0.95 * len(runtimes)) - 1)]) if runtimes else None

    outbox_pending = db.scalar(select(func.count(OutboxEvent.id)).where(OutboxEvent.published_at.is_(None))) or 0

    llm_rows = db.execute(
        select(LlmRun.status, func.count(LlmRun.id))
        .where(LlmRun.organization_id == org_id)
        .group_by(LlmRun.status)
    ).all()
    llm_stats = {row[0]: int(row[1]) for row in llm_rows}

    worker_heartbeat = None
    redis_ok = False
    try:
        rclient = redis.from_url(get_settings().redis_url, decode_responses=True, socket_connect_timeout=0.5)
        redis_ok = bool(rclient.ping())
        hb_raw = rclient.get("eci_worker:heartbeat")
        if hb_raw:
            worker_heartbeat = hb_raw
    except Exception:
        redis_ok = False

    worker_alive = False
    if worker_heartbeat:
        try:
            hb_dt = datetime.fromisoformat(worker_heartbeat)
            worker_alive = (datetime.now(timezone.utc) - hb_dt) < timedelta(seconds=35)
        except ValueError:
            worker_alive = False

    return {
        "organization_id": str(org_id),
        "total_scans": int(total_scans),
        "pending_reviews": int(pending_reviews),
        "job_counts": job_counts,
        "queue_depth": job_counts.get("QUEUED", 0) + job_counts.get("RETRY_WAIT", 0),
        "outbox_pending": int(outbox_pending),
        "cache_hits": int(cache_hits),
        "cache_hit_rate": cache_hit_rate,
        "runtime_ms_p50": p50_ms,
        "runtime_ms_p95": p95_ms,
        "redis_connected": redis_ok,
        "worker_alive": worker_alive,
        "worker_last_heartbeat": worker_heartbeat,
        "llm_stats": llm_stats,
        "llm_enabled": get_settings().llm_enabled,
    }
