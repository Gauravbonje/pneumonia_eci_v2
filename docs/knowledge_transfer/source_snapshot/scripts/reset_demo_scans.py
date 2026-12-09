"""Reset scan/job/review/audit rows in eci_trustops while preserving users, orgs, models, and policies."""

from __future__ import annotations

import shutil

import redis
from sqlalchemy import text

from platform_shared.config import get_settings
from platform_shared.database import get_engine


def reset_runtime_data() -> None:
    settings = get_settings()
    engine = get_engine(settings.database_url)
    with engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE TABLE llm_runs, xai_artifacts, review_records, analysis_results, "
                "job_events, outbox_events, idempotency_keys, processing_jobs, scans, audit_events "
                "RESTART IDENTITY CASCADE"
            )
        )

    storage_root = settings.storage_root
    if storage_root.exists():
        for child in storage_root.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()

    for db_idx in (0, 1, 2):
        rclient = redis.Redis(host="127.0.0.1", port=6379, db=db_idx)
        rclient.flushdb()

    print("Cleared scan/job/audit tables, private storage artifacts, and Redis queue DBs cleanly.")


if __name__ == "__main__":
    reset_runtime_data()
