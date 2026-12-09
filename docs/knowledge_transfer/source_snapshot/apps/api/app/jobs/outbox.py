"""Transactional outbox publisher dispatching pending jobs to Celery/Redis with retry tracking."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from celery import Celery
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.app.core.logging_config import get_logger
from platform_shared.config import get_settings
from platform_shared.models import OutboxEvent

logger = get_logger("outbox")

_celery_sender: Celery | None = None


def get_celery_sender() -> Celery:
    global _celery_sender
    if _celery_sender is None:
        settings = get_settings()
        _celery_sender = Celery(
            "eci_trustops",
            broker=settings.celery_broker_url,
            backend=settings.celery_result_backend,
        )
        _celery_sender.conf.update(
            broker_connection_retry_on_startup=True,
            task_serializer="json",
            accept_content=["json"],
            result_serializer="json",
        )
    return _celery_sender


def dispatch_pending_outbox(db: Session, batch_size: int = 20) -> int:
    """Publish due outbox events to Redis/Celery without silent job loss."""
    now = datetime.now(timezone.utc)
    events = list(
        db.scalars(
            select(OutboxEvent)
            .where(OutboxEvent.published_at.is_(None), OutboxEvent.next_retry_at <= now)
            .order_by(OutboxEvent.created_at.asc())
            .limit(batch_size)
            .with_for_update(skip_locked=True)
        )
    )
    if not events:
        return 0

    sender = get_celery_sender()
    dispatched = 0
    for ev in events:
        try:
            if ev.event_type == "JOB_ENQUEUE_REQUESTED":
                sender.send_task(
                    "eci_worker.process_scan_job",
                    kwargs={"job_id": str(ev.aggregate_id), "correlation_id": ev.payload.get("correlation_id", "-")},
                    queue="eci_inference",
                )
            ev.published_at = datetime.now(timezone.utc)
            ev.last_error = None
            dispatched += 1
        except Exception as exc:
            ev.attempts += 1
            backoff_seconds = min(60, 2 ** min(ev.attempts, 5))
            ev.next_retry_at = datetime.now(timezone.utc) + timedelta(seconds=backoff_seconds)
            ev.last_error = str(exc)[:400]
            logger.warning(
                "outbox_publish_failed",
                extra={"extra_fields": {"outbox_id": str(ev.id), "attempts": ev.attempts}},
            )
    db.commit()
    return dispatched
