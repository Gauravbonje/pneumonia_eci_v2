"""Celery worker configuration tuned for Apple Silicon MPS safety and crash recovery."""

from __future__ import annotations

from celery import Celery

from platform_shared.config import get_settings

settings = get_settings()

celery_app = Celery(
    "eci_trustops_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["apps.worker.tasks"],
)

celery_app.conf.update(
    task_default_queue="eci_inference",
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    worker_concurrency=1,
    broker_connection_retry_on_startup=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
)
