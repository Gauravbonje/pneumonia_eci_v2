"""Append-only application audit logging service."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from apps.api.app.core.logging_config import correlation_id_var
from platform_shared.models import AuditEvent
from platform_shared.security import redact_sensitive_fields


def record_audit_event(
    db: Session,
    *,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    outcome: str = "SUCCESS",
    organization_id: uuid.UUID | None = None,
    actor_user_id: uuid.UUID | None = None,
    ip_address: str | None = None,
    details: dict[str, Any] | None = None,
) -> AuditEvent:
    event = AuditEvent(
        organization_id=organization_id,
        actor_user_id=actor_user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        correlation_id=correlation_id_var.get(),
        ip_address=ip_address,
        details=redact_sensitive_fields(details or {}),
    )
    db.add(event)
    db.flush()
    return event
