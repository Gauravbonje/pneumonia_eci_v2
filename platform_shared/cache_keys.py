"""Version-isolated cache key builder preventing cross-tenant and stale-model hits."""

from __future__ import annotations

import hashlib
import json
import uuid


def compute_xai_config_hash(fast_mode: bool, methods: tuple[str, ...], eci_version: str) -> str:
    payload = json.dumps(
        {"fast_mode": fast_mode, "methods": list(methods), "eci_version": eci_version},
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def build_analysis_cache_key(
    *,
    organization_id: uuid.UUID,
    image_sha256: str,
    model_checkpoint_sha256: str,
    preprocessing_version: str,
    xai_config_hash: str,
    eci_version: str,
    policy_version_id: uuid.UUID,
) -> str:
    canonical = json.dumps(
        {
            "organization_id": str(organization_id),
            "image_sha256": image_sha256,
            "model_checkpoint_sha256": model_checkpoint_sha256,
            "preprocessing_version": preprocessing_version,
            "xai_config_hash": xai_config_hash,
            "eci_version": eci_version,
            "policy_version_id": str(policy_version_id),
        },
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
