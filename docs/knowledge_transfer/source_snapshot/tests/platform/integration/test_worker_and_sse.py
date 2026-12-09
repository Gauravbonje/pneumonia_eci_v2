"""End-to-end integration tests for Worker MPS Inference, Cache Isolation, Stale Lease Recovery, and Reviews."""

from __future__ import annotations

import os
import subprocess
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from apps.worker.tasks import _execute_job_pipeline, recover_stale_jobs
from platform_shared.config import ROOT_DIR, get_settings
from platform_shared.database import get_session_factory
from platform_shared.models import OutboxEvent, ProcessingJob
from scripts.seed_demo import seed_database


@pytest.fixture(scope="module")
def e2e_api_env():
    settings = get_settings()
    os.environ["DATABASE_URL"] = settings.test_database_url
    get_settings.cache_clear()
    subprocess.run(
        ["/Users/gauravyadav/miniconda3/envs/eci_v2/bin/alembic", "upgrade", "head"],
        cwd=str(ROOT_DIR),
        env=os.environ.copy(),
        check=True,
    )
    creds = seed_database(settings.test_database_url)
    acct_map = {a["label"]: a for a in creds["accounts"]}

    from apps.api.app.main import create_app
    app = create_app()
    client = TestClient(app)
    return {
        "client": client,
        "accounts": acct_map,
        "factory": get_session_factory(settings.test_database_url),
    }


def _login(client: TestClient, acct: dict) -> str:
    resp = client.post(
        "/api/v1/auth/login",
        json={"phone": acct["phone"], "password": acct["password"], "organization_slug": acct["organization_slug"]},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["csrf_token"]


def test_real_xray_pipeline_cache_and_review_workflow(e2e_api_env):
    client: TestClient = e2e_api_env["client"]
    accts = e2e_api_env["accounts"]
    factory = e2e_api_env["factory"]

    sample_img = ROOT_DIR / "data/raw/chest_xray/test/PNEUMONIA/person100_bacteria_482.jpeg"
    assert sample_img.exists(), "Required public test image missing"
    raw_bytes = sample_img.read_bytes()

    # Health probes must pass with Postgres + Redis up
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200

    # 1. Operator uploads actual public radiograph
    op_csrf = _login(client, accts["alpha_operator"])
    up1 = client.post(
        "/api/v1/scans",
        headers={"X-CSRF-Token": op_csrf},
        files={"file": ("person100_bacteria_482.jpeg", raw_bytes, "image/jpeg")},
        data={"fast_mode": "true"},
    )
    assert up1.status_code == 202, up1.text
    scan1_id = up1.json()["scan_id"]
    job1_id = up1.json()["job_id"]

    # Execute actual worker task pipeline cleanly (deterministic synchronous call in test)
    res1 = _execute_job_pipeline(uuid.UUID(job1_id), correlation_id="test-corr-1")
    assert res1["status"] == "COMPLETED"

    # Fetch analysis & verify 4 XAI + lung mask artifacts + policy decision
    analysis1 = client.get(f"/api/v1/scans/{scan1_id}/analysis")
    assert analysis1.status_code == 200, analysis1.text
    body1 = analysis1.json()
    assert body1["predicted_label"] in {"NORMAL", "PNEUMONIA"}
    assert 0.0 <= body1["model_probability"] <= 1.0
    assert 0.0 <= body1["eci_score"] <= 1.0
    assert len(body1["artifacts"]) == 5  # 1 lung mask + 4 XAI overlays
    assert body1["evidence_summary"]["fallback_used"] is True  # LLM disabled default

    # Artifact endpoint serves real PNG bytes privately
    art_url = body1["artifacts"][0]["url"]
    art_resp = client.get(art_url)
    assert art_resp.status_code == 200
    assert art_resp.headers["x-content-type-options"] == "nosniff"
    assert art_resp.content[:8] == b"\x89PNG\r\n\x1a\n"

    # SSE endpoint replays all historical job events and ends cleanly
    sse_resp = client.get(f"/api/v1/jobs/{job1_id}/events")
    assert sse_resp.status_code == 200
    assert "JOB_COMPLETED" in sse_resp.text
    assert "STREAM_END" in sse_resp.text

    # 2. Second upload of same radiograph in SAME org hits version-isolated cache
    up2 = client.post(
        "/api/v1/scans",
        headers={"X-CSRF-Token": op_csrf},
        files={"file": ("duplicate_same_org.jpeg", raw_bytes, "image/jpeg")},
        data={"fast_mode": "true"},
    )
    assert up2.status_code == 202
    job2_id = up2.json()["job_id"]
    res2 = _execute_job_pipeline(uuid.UUID(job2_id), correlation_id="test-corr-2")
    assert res2["status"] == "COMPLETED"
    assert res2["cache_hit"] is True

    # 3. Upload same radiograph in BETA org MUST NOT hit Alpha's cache
    beta_csrf = _login(client, accts["beta_operator"])
    up3 = client.post(
        "/api/v1/scans",
        headers={"X-CSRF-Token": beta_csrf},
        files={"file": ("beta_xray.jpeg", raw_bytes, "image/jpeg")},
        data={"fast_mode": "true"},
    )
    assert up3.status_code == 202
    res3 = _execute_job_pipeline(uuid.UUID(up3.json()["job_id"]), correlation_id="test-corr-3")
    assert res3["status"] == "COMPLETED"
    assert res3.get("cache_hit") is not True

    # 4. Reviewer logs in, inspects review queue, submits review + verifies optimistic concurrency lock
    rev_csrf = _login(client, accts["alpha_reviewer"])
    queue = client.get("/api/v1/reviews")
    assert queue.status_code == 200
    assert any(item["scan_id"] == scan1_id for item in queue.json()["items"])

    rev_ok = client.post(
        f"/api/v1/scans/{scan1_id}/reviews",
        headers={"X-CSRF-Token": rev_csrf},
        json={
            "decision": "EXPLANATION_UNRELIABLE",
            "explanation_quality": "MISLEADING_OR_SHORTCUT",
            "notes": "Corner penalty elevated; explanation did not concentrate inside parenchyma.",
            "expected_version": 1,
        },
    )
    assert rev_ok.status_code == 201, rev_ok.text
    assert rev_ok.json()["review_status"] == "REVIEWED"
    assert rev_ok.json()["review_version"] == 2

    # Stale expected_version=1 must fail with 409 Conflict
    rev_conflict = client.post(
        f"/api/v1/scans/{scan1_id}/reviews",
        headers={"X-CSRF-Token": rev_csrf},
        json={
            "decision": "AGREE_WITH_MODEL_OUTPUT",
            "explanation_quality": "ADEQUATE",
            "notes": "Conflicting stale write attempt",
            "expected_version": 1,
        },
    )
    assert rev_conflict.status_code == 409

    # 5. Stale worker lease crash recovery test
    with factory() as db:
        job_row = db.get(ProcessingJob, uuid.UUID(job2_id))
        assert job_row is not None
        job_row.status = "PROCESSING"
        job_row.attempt_count = 1
        job_row.lease_expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
        db.commit()

        recovered = recover_stale_jobs(db)
        db.commit()
        assert recovered >= 1
        db.refresh(job_row)
        assert job_row.status == "RETRY_WAIT"
        assert job_row.failure_code == "WORKER_LEASE_EXPIRED"
        # Verify outbox event emitted for recovery
        pending_ev = db.query(OutboxEvent).filter(OutboxEvent.aggregate_id == job_row.id).first()
        assert pending_ev is not None
