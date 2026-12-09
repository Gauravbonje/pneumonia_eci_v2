"""Idempotent database seeder for Model Registry, Policy Versions, and Synthetic Demo Organizations."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
from datetime import datetime, timezone

from sqlalchemy import select

from platform_shared.config import ROOT_DIR, get_settings
from platform_shared.database import get_session_factory
from platform_shared.models import Membership, ModelVersion, Organization, PolicyVersion, User
from platform_shared.security import hash_password, normalize_phone

CREDS_FILE = ROOT_DIR / ".demo_credentials.local.json"


def _load_or_generate_demo_passwords() -> dict[str, str]:
    if CREDS_FILE.exists():
        data = json.loads(CREDS_FILE.read_text(encoding="utf-8"))
        return {acc["label"]: acc["password"] for acc in data.get("accounts", [])}

    return {
        "alpha_operator": f"Op@{secrets.token_urlsafe(8)}",
        "alpha_reviewer": f"Rev@{secrets.token_urlsafe(8)}",
        "alpha_admin": f"Adm@{secrets.token_urlsafe(8)}",
        "beta_operator": f"BetaOp@{secrets.token_urlsafe(8)}",
    }


def seed_database(database_url: str | None = None) -> dict:
    settings = get_settings()
    factory = get_session_factory(database_url or settings.database_url)
    passwords = _load_or_generate_demo_passwords()

    ckpt_dir = ROOT_DIR / "outputs" / "checkpoints"
    mitigated_path = ckpt_dir / "mitigated_efficientnet_b4.pt"
    baseline_path = ckpt_dir / "baseline_efficientnet_b4.pt"
    if not mitigated_path.exists() or not baseline_path.exists():
        raise FileNotFoundError("Required PyTorch checkpoints missing under outputs/checkpoints/.")

    mitigated_sha = hashlib.sha256(mitigated_path.read_bytes()).hexdigest()
    baseline_sha = hashlib.sha256(baseline_path.read_bytes()).hexdigest()

    metrics_file = ROOT_DIR / "outputs" / "reports" / "model_comparison_metrics.json"
    eval_metrics = json.loads(metrics_file.read_text(encoding="utf-8")) if metrics_file.exists() else {}

    account_specs = [
        {
            "label": "alpha_operator",
            "org_slug": "org-alpha",
            "org_name": "Alpha Thoracic Research Center (Synthetic)",
            "phone": "+919000000101",
            "full_name": "Demo Operator (Alpha)",
            "role": "operator",
        },
        {
            "label": "alpha_reviewer",
            "org_slug": "org-alpha",
            "org_name": "Alpha Thoracic Research Center (Synthetic)",
            "phone": "+919000000102",
            "full_name": "Demo Reviewer (Alpha)",
            "role": "reviewer",
        },
        {
            "label": "alpha_admin",
            "org_slug": "org-alpha",
            "org_name": "Alpha Thoracic Research Center (Synthetic)",
            "phone": "+919000000103",
            "full_name": "Demo Administrator (Alpha)",
            "role": "admin",
        },
        {
            "label": "beta_operator",
            "org_slug": "org-beta",
            "org_name": "Beta Pulmonary Institute (Synthetic)",
            "phone": "+919000000201",
            "full_name": "Demo Operator (Beta)",
            "role": "operator",
        },
    ]

    with factory() as db:
        orgs_by_slug: dict[str, Organization] = {}
        for slug, name in {s["org_slug"]: s["org_name"] for s in account_specs}.items():
            org = db.scalar(select(Organization).where(Organization.slug == slug))
            if org is None:
                org = Organization(slug=slug, name=name)
                db.add(org)
                db.flush()
            orgs_by_slug[slug] = org

        for spec in account_specs:
            phone_e164 = normalize_phone(spec["phone"])
            user = db.scalar(select(User).where(User.phone_e164 == phone_e164))
            pw = passwords[spec["label"]]
            if user is None:
                user = User(
                    phone_e164=phone_e164,
                    full_name=spec["full_name"],
                    password_hash=hash_password(pw),
                    is_active=True,
                    phone_verified=False,
                )
                db.add(user)
                db.flush()
            else:
                user.password_hash = hash_password(pw)
                user.full_name = spec["full_name"]

            org = orgs_by_slug[spec["org_slug"]]
            mem = db.scalar(
                select(Membership).where(Membership.user_id == user.id, Membership.organization_id == org.id)
            )
            if mem is None:
                db.add(Membership(user_id=user.id, organization_id=org.id, role=spec["role"], is_active=True))

        # Model Registry Entries
        models_spec = [
            {
                "name": "efficientnet-b4-baseline",
                "version_tag": "v1.0-baseline",
                "architecture": "efficientnet-b4",
                "relpath": "outputs/checkpoints/baseline_efficientnet_b4.pt",
                "sha256": baseline_sha,
                "eval_prov": eval_metrics.get("baseline", {}),
                "is_active": False,
            },
            {
                "name": "efficientnet-b4-mitigated",
                "version_tag": "v2.0-mitigated",
                "architecture": "efficientnet-b4",
                "relpath": "outputs/checkpoints/mitigated_efficientnet_b4.pt",
                "sha256": mitigated_sha,
                "eval_prov": eval_metrics.get("mitigated", {}),
                "is_active": True,
            },
        ]
        for ms in models_spec:
            mv = db.scalar(
                select(ModelVersion).where(
                    ModelVersion.name == ms["name"], ModelVersion.version_tag == ms["version_tag"]
                )
            )
            if mv is None:
                mv = ModelVersion(
                    name=ms["name"],
                    version_tag=ms["version_tag"],
                    architecture=ms["architecture"],
                    checkpoint_relpath=ms["relpath"],
                    checkpoint_sha256=ms["sha256"],
                    preprocessing_version="clahe_380_v1",
                    class_mapping={"0": "NORMAL", "1": "PNEUMONIA"},
                    training_provenance={"dataset": "Kermany_Pediatric_CXR_ZeroLeakage", "epochs": 15},
                    evaluation_provenance=ms["eval_prov"],
                    validation_status="VALIDATED",
                    is_active=ms["is_active"],
                    activated_at=datetime.now(timezone.utc) if ms["is_active"] else None,
                )
                db.add(mv)

        # Policy Versions (explicitly preserving threshold semantics)
        policies_spec = [
            {
                "policy_key": "eci_research_default",
                "version_tag": "v2.0",
                "eci_low_threshold": 0.45,
                "eci_high_threshold": 0.70,
                "corner_penalty_threshold": 0.25,
                "lung_overlap_min_threshold": 0.20,
                "threshold_basis": "configs.base_config_multiplicative_eci",
                "notes": (
                    "Preserves original ECI_LOW_THRESHOLD=0.45 and ECI_HIGH_THRESHOLD=0.70 from "
                    "configs/base_config.py paired with multiplicative calculator.py. Note: multiplicative ECI "
                    "values typically fall below 0.15 on cross-paradigm raw attributions, triggering conservative review."
                ),
                "is_active": True,
            },
            {
                "policy_key": "paper_linear_reference",
                "version_tag": "v2.1-doc",
                "eci_low_threshold": 0.60,
                "eci_high_threshold": 0.75,
                "corner_penalty_threshold": 0.25,
                "lung_overlap_min_threshold": 0.25,
                "threshold_basis": "paper_tau_0.60_uncalibrated_reference",
                "notes": (
                    "Reference policy capturing paper threshold tau=0.60 for comparative research audits."
                ),
                "is_active": False,
            },
        ]
        for ps in policies_spec:
            pv = db.scalar(
                select(PolicyVersion).where(
                    PolicyVersion.policy_key == ps["policy_key"], PolicyVersion.version_tag == ps["version_tag"]
                )
            )
            if pv is None:
                db.add(
                    PolicyVersion(
                        policy_key=ps["policy_key"],
                        version_tag=ps["version_tag"],
                        eci_version="v2",
                        eci_low_threshold=ps["eci_low_threshold"],
                        eci_high_threshold=ps["eci_high_threshold"],
                        corner_penalty_threshold=ps["corner_penalty_threshold"],
                        lung_overlap_min_threshold=ps["lung_overlap_min_threshold"],
                        require_all_four_methods=True,
                        threshold_basis=ps["threshold_basis"],
                        notes=ps["notes"],
                        is_active=ps["is_active"],
                    )
                )

        db.commit()

    exported = {
        "warning": "Local development demonstration credentials only. Never commit or reuse in production.",
        "accounts": [
            {
                "label": spec["label"],
                "organization_slug": spec["org_slug"],
                "role": spec["role"],
                "phone": spec["phone"],
                "password": passwords[spec["label"]],
            }
            for spec in account_specs
        ],
    }
    CREDS_FILE.write_text(json.dumps(exported, indent=2), encoding="utf-8")
    os.chmod(CREDS_FILE, 0o600)
    return exported


if __name__ == "__main__":
    result = seed_database()
    print(f"Seeded {len(result['accounts'])} synthetic demo accounts into eci_trustops. Credentials written to .demo_credentials.local.json (chmod 600).")
