"""Phase 2 PostgreSQL schema, Alembic migration, constraint, and isolation integration tests."""

from __future__ import annotations

import os
import subprocess
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from platform_shared.config import ROOT_DIR, get_settings
from platform_shared.database import get_session_factory
from platform_shared.models import (
    Membership,
    ModelVersion,
    Organization,
    PolicyVersion,
    ProcessingJob,
    Scan,
    User,
)
from platform_shared.security import hash_password


@pytest.fixture(scope="module")
def test_db_session_factory():
    settings = get_settings()
    env = os.environ.copy()
    env["DATABASE_URL"] = settings.test_database_url
    subprocess.run(
        [
            "/Users/gauravyadav/miniconda3/envs/eci_v2/bin/alembic",
            "-x",
            f"url={settings.test_database_url}",
            "upgrade",
            "head",
        ],
        cwd=str(ROOT_DIR),
        env=env,
        check=True,
    )
    # Also test migration repeatability (downgrade 1 step then upgrade head)
    subprocess.run(
        ["/Users/gauravyadav/miniconda3/envs/eci_v2/bin/alembic", "downgrade", "base"],
        cwd=str(ROOT_DIR),
        env=env,
        check=True,
    )
    subprocess.run(
        ["/Users/gauravyadav/miniconda3/envs/eci_v2/bin/alembic", "upgrade", "head"],
        cwd=str(ROOT_DIR),
        env=env,
        check=True,
    )
    return get_session_factory(settings.test_database_url)


def test_constraints_rollbacks_and_fk(test_db_session_factory):
    factory = test_db_session_factory
    suffix = uuid.uuid4().hex[:8]
    with factory() as db:
        org = Organization(slug=f"org-{suffix}", name=f"Org {suffix}")
        user = User(
            phone_e164=f"+919999{int(suffix[:6], 16) % 1000000:06d}",
            full_name="Test Operator",
            password_hash=hash_password("StrongPass#123"),
        )
        db.add_all([org, user])
        db.commit()

        # Invalid role constraint must fail
        bad_mem = Membership(user_id=user.id, organization_id=org.id, role="superhacker")
        db.add(bad_mem)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        # Valid membership succeeds
        mem = Membership(user_id=user.id, organization_id=org.id, role="operator")
        db.add(mem)
        db.commit()

        # Duplicate user-org membership must fail
        dup_mem = Membership(user_id=user.id, organization_id=org.id, role="reviewer")
        db.add(dup_mem)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        # Invalid FK on scan must fail
        bad_scan = Scan(
            organization_id=uuid.uuid4(),
            uploaded_by_user_id=user.id,
            storage_key=f"org_missing/scans/{uuid.uuid4()}.jpg",
            original_filename_sanitized="x.jpg",
            mime_type="image/jpeg",
            file_size_bytes=1024,
            width=380,
            height=380,
            image_sha256="a" * 64,
        )
        db.add(bad_scan)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_job_status_check_constraint(test_db_session_factory):
    factory = test_db_session_factory
    suffix = uuid.uuid4().hex[:8]
    with factory() as db:
        org = Organization(slug=f"org-j-{suffix}", name="Org Job")
        user = User(
            phone_e164=f"+918888{int(suffix[:6], 16) % 1000000:06d}",
            full_name="Job User",
            password_hash=hash_password("StrongPass#123"),
        )
        model = ModelVersion(
            name=f"effb4-{suffix}",
            version_tag="v1.0",
            architecture="efficientnet-b4",
            checkpoint_relpath="outputs/checkpoints/mitigated_efficientnet_b4.pt",
            checkpoint_sha256="b" * 64,
            preprocessing_version="clahe_v1",
            class_mapping={"0": "NORMAL", "1": "PNEUMONIA"},
            validation_status="VALIDATED",
            is_active=True,
            activated_at=datetime.now(timezone.utc),
        )
        policy = PolicyVersion(
            policy_key=f"pol-{suffix}",
            version_tag="v1",
            eci_version="v2",
            eci_low_threshold=0.45,
            eci_high_threshold=0.70,
            corner_penalty_threshold=0.35,
            lung_overlap_min_threshold=0.20,
            require_all_four_methods=True,
            threshold_basis="research_default",
            notes="Test policy",
            is_active=True,
        )
        db.add_all([org, user, model, policy])
        db.flush()

        scan = Scan(
            organization_id=org.id,
            uploaded_by_user_id=user.id,
            storage_key=f"org_{org.id}/scans/{uuid.uuid4()}.jpg",
            original_filename_sanitized="test.jpg",
            mime_type="image/jpeg",
            file_size_bytes=2048,
            width=380,
            height=380,
            image_sha256="c" * 64,
        )
        db.add(scan)
        db.flush()

        bad_job = ProcessingJob(
            organization_id=org.id,
            scan_id=scan.id,
            created_by_user_id=user.id,
            model_version_id=model.id,
            policy_version_id=policy.id,
            status="INVALID_STATUS",
            xai_config_hash="d" * 64,
            cache_key="e" * 64,
            correlation_id="corr-1",
            lease_expires_at=datetime.now(timezone.utc) + timedelta(minutes=2),
        )
        db.add(bad_job)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
