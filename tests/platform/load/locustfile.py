"""Locust load testing script for ECI TrustOps API and asynchronous job admission."""

from __future__ import annotations

import io
import json
import uuid
from pathlib import Path

from locust import HttpUser, between, events, task
from PIL import Image
import requests


def _make_png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(110, 120, 130)).save(buf, format="PNG")
    return buf.getvalue()


SAMPLE_PNG = _make_png_bytes()
_SHARED_COOKIES: dict[str, str] = {}
_SHARED_CSRF = ""


@events.test_start.add_listener
def _authenticate_once(environment, **kwargs) -> None:
    global _SHARED_COOKIES, _SHARED_CSRF
    creds_path = Path(__file__).resolve().parents[3] / ".demo_credentials.local.json"
    creds = json.loads(creds_path.read_text(encoding="utf-8"))
    op = next(a for a in creds["accounts"] if a["label"] == "alpha_operator")
    resp = requests.post(
        f"{environment.host}/api/v1/auth/login",
        json={
            "phone": op["phone"],
            "password": op["password"],
            "organization_slug": op["organization_slug"],
        },
        timeout=5,
    )
    if resp.status_code == 200:
        _SHARED_COOKIES = dict(resp.cookies)
        _SHARED_CSRF = resp.json().get("csrf_token", "")


class TrustOpsOperatorUser(HttpUser):
    wait_time = between(0.2, 0.8)

    def on_start(self) -> None:
        for k, v in _SHARED_COOKIES.items():
            self.client.cookies.set(k, v)
        self.csrf_token = _SHARED_CSRF

    @task(4)
    def list_scans_and_health(self) -> None:
        self.client.get("/health/live")
        self.client.get("/api/v1/scans?limit=20&offset=0")
        self.client.get("/api/v1/jobs?limit=20&offset=0")

    @task(1)
    def upload_scan_async(self) -> None:
        if not self.csrf_token:
            return
        with self.client.post(
            "/api/v1/scans",
            headers={
                "X-CSRF-Token": self.csrf_token,
                "Idempotency-Key": f"locust-{uuid.uuid4().hex}",
            },
            files={"file": ("load_test.png", SAMPLE_PNG, "image/png")},
            data={"fast_mode": "true"},
            catch_response=True,
        ) as resp:
            if resp.status_code in (202, 429):
                # 429 is intentional per-organization queue backpressure (max 25 active jobs)
                resp.success()
