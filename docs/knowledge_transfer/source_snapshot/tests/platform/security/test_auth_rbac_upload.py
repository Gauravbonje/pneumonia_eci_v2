"""Security, RBAC, Multi-Tenant Isolation, Upload Validation, and Idempotency API tests."""

from __future__ import annotations

import io
import os
import subprocess
import uuid
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from platform_shared.config import ROOT_DIR, get_settings
from platform_shared.database import get_session_factory
from scripts.seed_demo import seed_database


@pytest.fixture(scope="module")
def api_ctx():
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
    return {"client": client, "accounts": acct_map, "factory": get_session_factory(settings.test_database_url)}


def _valid_png_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (64, 64), color=(120, 120, 120))
    img.save(buf, format="PNG")
    return buf.getvalue()


def _login(client: TestClient, acct: dict) -> str:
    resp = client.post(
        "/api/v1/auth/login",
        json={"phone": acct["phone"], "password": acct["password"], "organization_slug": acct["organization_slug"]},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["csrf_token"]


def test_unauthenticated_and_invalid_login_rejected(api_ctx):
    client: TestClient = api_ctx["client"]
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/scans").status_code == 401
    assert client.get("/api/v1/admin/metrics").status_code == 401

    bad = client.post("/api/v1/auth/login", json={"phone": "+919000000101", "password": "WrongPassword!"})
    assert bad.status_code == 401


def test_rbac_upload_csrf_idempotency_and_cross_tenant_isolation(api_ctx):
    client: TestClient = api_ctx["client"]
    accts = api_ctx["accounts"]

    # 1. Login as Alpha Operator
    op_csrf = _login(client, accts["alpha_operator"])

    # CSRF missing must fail on upload
    no_csrf = client.post(
        "/api/v1/scans",
        files={"file": ("xray.png", _valid_png_bytes(), "image/png")},
    )
    assert no_csrf.status_code == 403

    # Corrupt file & spoofed extension rejected
    spoof = client.post(
        "/api/v1/scans",
        headers={"X-CSRF-Token": op_csrf},
        files={"file": ("malware.jpg", b"not-a-real-jpeg-executable-payload", "image/jpeg")},
    )
    assert spoof.status_code in (400, 415)

    # Valid upload with Idempotency-Key (avoid dispatching real celery in API unit-security test)
    img_bytes = _valid_png_bytes()
    idemp_key = f"idemp-{uuid.uuid4().hex}"
    with patch("apps.api.app.scans.router.dispatch_pending_outbox", return_value=1):
        r1 = client.post(
            "/api/v1/scans",
            headers={"X-CSRF-Token": op_csrf, "Idempotency-Key": idemp_key},
            files={"file": ("../../etc/passwd_scan.png", img_bytes, "image/png")},
            data={"fast_mode": "true"},
        )
        assert r1.status_code == 202, r1.text
        scan_id = r1.json()["scan_id"]
        job_id = r1.json()["job_id"]

        # Replay identical payload returns same response
        r2 = client.post(
            "/api/v1/scans",
            headers={"X-CSRF-Token": op_csrf, "Idempotency-Key": idemp_key},
            files={"file": ("scan.png", img_bytes, "image/png")},
            data={"fast_mode": "true"},
        )
        assert r2.status_code == 202
        assert r2.json()["scan_id"] == scan_id

        # Reusing same Idempotency-Key with DIFFERENT payload -> 409 Conflict
        other_buf = io.BytesIO()
        Image.new("RGB", (64, 64), color=(10, 20, 30)).save(other_buf, format="PNG")
        r3 = client.post(
            "/api/v1/scans",
            headers={"X-CSRF-Token": op_csrf, "Idempotency-Key": idemp_key},
            files={"file": ("scan2.png", other_buf.getvalue(), "image/png")},
            data={"fast_mode": "true"},
        )
        assert r3.status_code == 409

    # Operator cannot access reviewer queue, submit review, activate model, or read admin metrics
    assert client.get("/api/v1/reviews").status_code == 403
    assert client.get("/api/v1/admin/metrics").status_code == 403
    assert (
        client.post(
            f"/api/v1/scans/{scan_id}/reviews",
            headers={"X-CSRF-Token": op_csrf},
            json={
                "decision": "AGREE_WITH_MODEL_OUTPUT",
                "explanation_quality": "ADEQUATE",
                "notes": "Operator attempting review escalation",
                "expected_version": 1,
            },
        ).status_code
        == 403
    )

    models_resp = client.get("/api/v1/models")
    assert models_resp.status_code == 200
    first_model_id = models_resp.json()["models"][0]["id"]
    assert (
        client.post(
            f"/api/v1/models/{first_model_id}/activate",
            headers={"X-CSRF-Token": op_csrf},
        ).status_code
        == 403
    )

    # Logout revokes session immediately
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": op_csrf}).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401

    # 2. Login as Beta Operator (Different Organization!) -> MUST NOT access Alpha's scan, job, artifact, or SSE
    beta_csrf = _login(client, accts["beta_operator"])
    assert client.get(f"/api/v1/scans/{scan_id}").status_code == 404
    assert client.get(f"/api/v1/jobs/{job_id}").status_code == 404
    assert client.get(f"/api/v1/jobs/{job_id}/events").status_code == 404
    assert client.get(f"/api/v1/artifacts/scan-{scan_id}").status_code == 404
    assert client.post(f"/api/v1/jobs/{job_id}/cancel", headers={"X-CSRF-Token": beta_csrf}).status_code == 404

    # 3. Login as Alpha Admin -> Admin has metrics/audit/models, but CANNOT submit clinical reviews
    adm_csrf = _login(client, accts["alpha_admin"])
    assert client.get("/api/v1/admin/metrics").status_code == 200
    assert client.get("/api/v1/admin/audit").status_code == 200
    assert (
        client.post(
            f"/api/v1/scans/{scan_id}/reviews",
            headers={"X-CSRF-Token": adm_csrf},
            json={
                "decision": "AGREE_WITH_MODEL_OUTPUT",
                "explanation_quality": "ADEQUATE",
                "notes": "Admin separation of duties check",
                "expected_version": 1,
            },
        ).status_code
        == 403
    )
