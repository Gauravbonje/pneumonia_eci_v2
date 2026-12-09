"""Asynchronous AI processing tasks, lease heartbeat, and stale-job crash recovery."""

from __future__ import annotations

import json
import os
import socket
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import redis
from celery.signals import worker_ready
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from apps.worker.celery_app import celery_app
from apps.worker.research_adapter import get_research_engine
from platform_shared.config import get_settings
from platform_shared.database import get_session_factory
from platform_shared.llm_adapter import LlmEvidenceInput, generate_evidence_summary
from platform_shared.models import (
    AnalysisResult,
    JobEvent,
    LlmRun,
    ModelVersion,
    OutboxEvent,
    PolicyVersion,
    ProcessingJob,
    Scan,
    XaiArtifact,
)
from platform_shared.policies import PolicyConfig, evaluate_policy
from platform_shared.storage import LocalPrivateStorage

LEASE_SECONDS = 180
_HEARTBEAT_THREAD_STARTED = False


def _worker_identity() -> str:
    return f"{socket.gethostname()}:{os.getpid()}"


def _redis_client() -> redis.Redis | None:
    try:
        return redis.from_url(get_settings().redis_url, decode_responses=True, socket_connect_timeout=0.5)
    except Exception:
        return None


def start_worker_heartbeat_daemon() -> None:
    global _HEARTBEAT_THREAD_STARTED
    if _HEARTBEAT_THREAD_STARTED:
        return
    _HEARTBEAT_THREAD_STARTED = True

    def _loop() -> None:
        factory = get_session_factory()
        while True:
            rclient = _redis_client()
            if rclient is not None:
                try:
                    rclient.set("eci_worker:heartbeat", datetime.now(timezone.utc).isoformat(), ex=45)
                except Exception:
                    pass
            try:
                with factory() as db:
                    recover_stale_jobs(db)
            except Exception:
                pass
            time.sleep(10)

    t = threading.Thread(target=_loop, daemon=True, name="eci-worker-heartbeat")
    t.start()


def _emit_job_event(
    db: Session,
    job: ProcessingJob,
    *,
    event_type: str,
    stage: str,
    status: str,
    stages_completed: int,
    payload: dict[str, Any] | None = None,
) -> None:
    next_seq = (
        db.scalar(select(func.coalesce(func.max(JobEvent.seq), 0)).where(JobEvent.job_id == job.id)) or 0
    ) + 1
    job.current_stage = stage
    job.stages_completed = stages_completed
    ev = JobEvent(
        job_id=job.id,
        organization_id=job.organization_id,
        seq=next_seq,
        event_type=event_type,
        stage=stage,
        status=status,
        payload=payload or {},
    )
    db.add(ev)
    db.commit()

    rclient = _redis_client()
    if rclient is not None:
        try:
            rclient.publish(f"job_events:{job.id}", json.dumps({"seq": next_seq, "event_type": event_type}))
        except Exception:
            pass


def recover_stale_jobs(db: Session) -> int:
    """Reclaim jobs whose worker lease expired before completion."""
    now = datetime.now(timezone.utc)
    stale_jobs = list(
        db.scalars(
            select(ProcessingJob)
            .where(
                ProcessingJob.status == "PROCESSING",
                ProcessingJob.lease_expires_at.is_not(None),
                ProcessingJob.lease_expires_at < now,
            )
            .with_for_update(skip_locked=True)
        )
    )
    recovered = 0
    for job in stale_jobs:
        if job.attempt_count < job.max_attempts:
            job.status = "RETRY_WAIT"
            job.current_stage = "STALE_LEASE_RECOVERED"
            job.lease_expires_at = None
            job.failure_code = "WORKER_LEASE_EXPIRED"
            job.failure_detail = "Worker lease expired prior to completion; scheduled for retry."
            db.add(
                OutboxEvent(
                    aggregate_type="processing_job",
                    aggregate_id=job.id,
                    event_type="JOB_ENQUEUE_REQUESTED",
                    payload={"job_id": str(job.id), "correlation_id": job.correlation_id},
                    next_retry_at=now,
                )
            )
            _emit_job_event(
                db,
                job,
                event_type="JOB_RETRY_SCHEDULED",
                stage="STALE_LEASE_RECOVERED",
                status="RETRY_WAIT",
                stages_completed=job.stages_completed,
                payload={"attempt_count": job.attempt_count},
            )
        else:
            job.status = "FAILED"
            job.current_stage = "FAILED"
            job.completed_at = now
            job.lease_expires_at = None
            job.failure_code = "WORKER_CRASH_RETRY_EXHAUSTED"
            job.failure_detail = "Maximum worker retry attempts exhausted after interruption."
            _emit_job_event(
                db,
                job,
                event_type="JOB_FAILED",
                stage="FAILED",
                status="FAILED",
                stages_completed=job.stages_completed,
                payload={"failure_code": job.failure_code},
            )
        recovered += 1
    return recovered


def _execute_job_pipeline(job_id: uuid.UUID, correlation_id: str = "-") -> dict[str, Any]:
    start_worker_heartbeat_daemon()
    settings = get_settings()
    factory = get_session_factory()
    storage = LocalPrivateStorage(settings.storage_root)

    with factory() as db:
        now = datetime.now(timezone.utc)
        job = db.scalar(
            select(ProcessingJob).where(ProcessingJob.id == job_id).with_for_update()
        )
        if job is None:
            return {"status": "NOT_FOUND", "job_id": str(job_id)}
        if job.status in {"COMPLETED", "CANCELLED"}:
            return {"status": "SKIPPED_TERMINAL", "job_id": str(job_id), "job_status": job.status}
        if job.status == "PROCESSING" and job.lease_expires_at and job.lease_expires_at > now:
            return {"status": "SKIPPED_ACTIVE_LEASE", "job_id": str(job_id)}

        job.status = "PROCESSING"
        job.attempt_count += 1
        job.worker_id = _worker_identity()
        job.started_at = job.started_at or now
        job.lease_expires_at = now + timedelta(seconds=LEASE_SECONDS)
        job.failure_code = None
        job.failure_detail = None
        db.commit()

        _emit_job_event(
            db,
            job,
            event_type="PROCESSING_STARTED",
            stage="PROCESSING_STARTED",
            status="PROCESSING",
            stages_completed=1,
            payload={"attempt": job.attempt_count, "worker_id": job.worker_id},
        )

        try:
            scan = db.get(Scan, job.scan_id)
            model_ver = db.get(ModelVersion, job.model_version_id)
            policy_ver = db.get(PolicyVersion, job.policy_version_id)
            if scan is None or model_ver is None or policy_ver is None:
                raise RuntimeError("Required job metadata missing.")

            # Check version-isolated cache strictly within same organization
            cached = db.scalar(
                select(AnalysisResult)
                .where(
                    AnalysisResult.cache_key == job.cache_key,
                    AnalysisResult.organization_id == job.organization_id,
                    AnalysisResult.is_valid_for_cache.is_(True),
                )
                .order_by(AnalysisResult.created_at.desc())
            )
            if cached is not None:
                cached_artifacts = list(
                    db.scalars(
                        select(XaiArtifact).where(
                            XaiArtifact.analysis_result_id == cached.id,
                            XaiArtifact.organization_id == job.organization_id,
                        )
                    )
                )
                analysis = AnalysisResult(
                    organization_id=job.organization_id,
                    scan_id=scan.id,
                    job_id=job.id,
                    model_version_id=model_ver.id,
                    policy_version_id=policy_ver.id,
                    cache_key=job.cache_key,
                    is_valid_for_cache=False,
                    predicted_label=cached.predicted_label,
                    model_probability=cached.model_probability,
                    device_used="cache",
                    lung_mask_source=cached.lung_mask_source,
                    eci_score=cached.eci_score,
                    mean_iou=cached.mean_iou,
                    lung_overlap=cached.lung_overlap,
                    corner_penalty=cached.corner_penalty,
                    agreement=cached.agreement,
                    eci_breakdown=cached.eci_breakdown,
                    method_runtime_ms=cached.method_runtime_ms,
                    policy_status=cached.policy_status,
                    triggered_rules=cached.triggered_rules,
                    policy_explanation=cached.policy_explanation,
                    total_runtime_ms=10,
                )
                db.add(analysis)
                db.flush()
                for src_art in cached_artifacts:
                    art_bytes = storage.read_bytes(src_art.storage_key)
                    new_key, new_sha = storage.store_artifact_bytes(
                        job.organization_id,
                        analysis.id,
                        f"{src_art.artifact_type}.png",
                        art_bytes,
                    )
                    db.add(
                        XaiArtifact(
                            organization_id=job.organization_id,
                            analysis_result_id=analysis.id,
                            artifact_type=src_art.artifact_type,
                            method_name=src_art.method_name,
                            status=src_art.status,
                            storage_key=new_key,
                            mime_type=src_art.mime_type,
                            sha256=new_sha,
                            runtime_ms=0,
                        )
                    )

                cached_llm = db.scalar(
                    select(LlmRun).where(
                        LlmRun.analysis_result_id == cached.id,
                        LlmRun.organization_id == job.organization_id,
                    )
                )
                if cached_llm is not None:
                    db.add(
                        LlmRun(
                            organization_id=job.organization_id,
                            analysis_result_id=analysis.id,
                            provider=cached_llm.provider,
                            model_name=cached_llm.model_name,
                            status=cached_llm.status,
                            fallback_used=cached_llm.fallback_used,
                            summary_payload=cached_llm.summary_payload,
                            latency_ms=0,
                            error_code=cached_llm.error_code,
                        )
                    )

                if cached.policy_status in {"REVIEW_REQUIRED", "INSUFFICIENT_EVIDENCE", "ANALYSIS_INVALID"}:
                    if scan.review_status == "NOT_REQUESTED":
                        scan.review_status = "PENDING_REVIEW"

                job.cache_hit = True
                job.status = "COMPLETED"
                job.lease_expires_at = None
                job.completed_at = datetime.now(timezone.utc)
                _emit_job_event(
                    db,
                    job,
                    event_type="JOB_COMPLETED",
                    stage="COMPLETED",
                    status="COMPLETED",
                    stages_completed=job.stages_total,
                    payload={"cache_hit": True, "analysis_id": str(analysis.id)},
                )
                return {"status": "COMPLETED", "cache_hit": True, "analysis_id": str(analysis.id)}

            t_pipeline_start = time.perf_counter()
            raw_bytes = storage.read_bytes(scan.storage_key)
            engine = get_research_engine()

            # Stage 2: Preprocessing & Model Load
            model = engine.load_model(model_ver.checkpoint_relpath, model_ver.checkpoint_sha256)
            img_clahe, img_tensor, display_rgb = engine.preprocess(raw_bytes)
            _emit_job_event(
                db,
                job,
                event_type="PREPROCESSING_COMPLETED",
                stage="PREPROCESSING_COMPLETED",
                status="PROCESSING",
                stages_completed=2,
                payload={"device": engine.active_device},
            )

            # Stage 3: Model Inference
            t_inf = time.perf_counter()
            predicted_label, model_probability = engine.predict(model, img_tensor)
            inf_ms = int((time.perf_counter() - t_inf) * 1000)
            _emit_job_event(
                db,
                job,
                event_type="MODEL_INFERENCE_COMPLETED",
                stage="MODEL_INFERENCE_COMPLETED",
                status="PROCESSING",
                stages_completed=3,
                payload={"predicted_label": predicted_label, "runtime_ms": inf_ms},
            )

            # Stage 4: Lung Segmentation
            job.lease_expires_at = datetime.now(timezone.utc) + timedelta(seconds=LEASE_SECONDS)
            t_mask = time.perf_counter()
            lung_mask, lung_mask_source, lung_png = engine.generate_lung_mask(img_clahe)
            mask_ms = int((time.perf_counter() - t_mask) * 1000)
            _emit_job_event(
                db,
                job,
                event_type="LUNG_MASK_COMPLETED",
                stage="LUNG_MASK_COMPLETED",
                status="PROCESSING",
                stages_completed=4,
                payload={"lung_mask_source": lung_mask_source, "runtime_ms": mask_ms},
            )

            # Stage 5: 4-Method XAI Explanation
            job.lease_expires_at = datetime.now(timezone.utc) + timedelta(seconds=LEASE_SECONDS)
            explanations = engine.explain(model, img_tensor, display_rgb, fast_mode=job.fast_mode)
            _emit_job_event(
                db,
                job,
                event_type="XAI_METHODS_COMPLETED",
                stage="XAI_METHODS_COMPLETED",
                status="PROCESSING",
                stages_completed=5,
                payload={m: res.status for m, res in explanations.items()},
            )

            # Stage 6: ECI Calculation
            t_eci = time.perf_counter()
            eci_raw = engine.calculate_eci(explanations, lung_mask)
            eci_ms = int((time.perf_counter() - t_eci) * 1000)
            _emit_job_event(
                db,
                job,
                event_type="ECI_COMPLETED",
                stage="ECI_COMPLETED",
                status="PROCESSING",
                stages_completed=6,
                payload={"eci_score": eci_raw.get("eci_score")},
            )

            # Stage 7: Deterministic Policy Engine
            policy_cfg = PolicyConfig(
                policy_key=policy_ver.policy_key,
                version_tag=policy_ver.version_tag,
                eci_version=policy_ver.eci_version,
                eci_low_threshold=policy_ver.eci_low_threshold,
                eci_high_threshold=policy_ver.eci_high_threshold,
                corner_penalty_threshold=policy_ver.corner_penalty_threshold,
                lung_overlap_min_threshold=policy_ver.lung_overlap_min_threshold,
                require_all_four_methods=policy_ver.require_all_four_methods,
                threshold_basis=policy_ver.threshold_basis,
            )
            policy_decision = evaluate_policy(
                eci_score=eci_raw.get("eci_score"),
                mean_iou=eci_raw.get("mean_iou"),
                lung_overlap=eci_raw.get("lung_overlap"),
                corner_penalty=eci_raw.get("corner_penalty"),
                method_status=eci_raw.get("method_status", {}),
                lung_mask_source=lung_mask_source,
                model_probability=model_probability,
                config=policy_cfg,
            )
            _emit_job_event(
                db,
                job,
                event_type="POLICY_EVALUATED",
                stage="POLICY_EVALUATED",
                status="PROCESSING",
                stages_completed=7,
                payload={"policy_status": policy_decision.policy_status},
            )

            # Stage 8: Optional LLM Summary (isolated, fallback-guaranteed) & Persist
            evidence_input = LlmEvidenceInput(
                predicted_label=predicted_label,
                model_probability=model_probability,
                eci_score=eci_raw.get("eci_score"),
                mean_iou=eci_raw.get("mean_iou"),
                lung_overlap=eci_raw.get("lung_overlap"),
                corner_penalty=eci_raw.get("corner_penalty"),
                lung_mask_source=lung_mask_source,
                policy_status=policy_decision.policy_status,
                triggered_rule_ids=[r["rule_id"] for r in policy_decision.triggered_rules],
                method_status=eci_raw.get("method_status", {}),
                model_version_tag=f"{model_ver.name}:{model_ver.version_tag}",
                policy_version_label=policy_decision.policy_version_label,
            )
            llm_res = generate_evidence_summary(
                evidence_input,
                llm_enabled=settings.llm_enabled,
                provider=settings.llm_provider,
                base_url=settings.llm_base_url,
                model_name=settings.llm_model,
                api_key=settings.llm_api_key,
                timeout_seconds=settings.llm_timeout_seconds,
                max_tokens=settings.llm_max_tokens,
            )

            total_ms = int((time.perf_counter() - t_pipeline_start) * 1000)
            runtime_map = {
                "inference_ms": inf_ms,
                "lung_mask_ms": mask_ms,
                "eci_ms": eci_ms,
                **{f"xai_{m}_ms": res.runtime_ms for m, res in explanations.items()},
            }
            valid_for_cache = policy_decision.policy_status in {"REVIEW_REQUIRED", "NO_ADDITIONAL_FLAG"} and all(
                r.status == "SUCCEEDED" for r in explanations.values()
            )

            analysis = AnalysisResult(
                organization_id=job.organization_id,
                scan_id=scan.id,
                job_id=job.id,
                model_version_id=model_ver.id,
                policy_version_id=policy_ver.id,
                cache_key=job.cache_key,
                is_valid_for_cache=valid_for_cache,
                predicted_label=predicted_label,
                model_probability=model_probability,
                device_used=engine.active_device,
                lung_mask_source=lung_mask_source,
                eci_score=eci_raw.get("eci_score"),
                mean_iou=eci_raw.get("mean_iou"),
                lung_overlap=eci_raw.get("lung_overlap"),
                corner_penalty=eci_raw.get("corner_penalty"),
                agreement=eci_raw.get("agreement"),
                eci_breakdown={
                    "pairwise_ious": eci_raw.get("pairwise_ious", {}),
                    "pairwise_ssims": eci_raw.get("pairwise_ssims", {}),
                    "lung_overlaps": eci_raw.get("lung_overlaps", {}),
                    "corner_penalties": eci_raw.get("corner_penalties", {}),
                    "method_status": eci_raw.get("method_status", {}),
                },
                method_runtime_ms=runtime_map,
                policy_status=policy_decision.policy_status,
                triggered_rules=policy_decision.triggered_rules,
                policy_explanation=policy_decision.deterministic_explanation,
                total_runtime_ms=total_ms,
            )
            db.add(analysis)
            db.flush()

            mask_key, mask_sha = storage.store_artifact_bytes(
                job.organization_id, analysis.id, "lung_mask.png", lung_png
            )
            db.add(
                XaiArtifact(
                    organization_id=job.organization_id,
                    analysis_result_id=analysis.id,
                    artifact_type="lung_mask",
                    method_name="lung_mask",
                    status="SUCCEEDED",
                    storage_key=mask_key,
                    mime_type="image/png",
                    sha256=mask_sha,
                    runtime_ms=mask_ms,
                )
            )

            for method_name, res in explanations.items():
                if res.status == "SUCCEEDED" and res.overlay_png_bytes is not None:
                    art_key, art_sha = storage.store_artifact_bytes(
                        job.organization_id, analysis.id, f"{method_name}_overlay.png", res.overlay_png_bytes
                    )
                    db.add(
                        XaiArtifact(
                            organization_id=job.organization_id,
                            analysis_result_id=analysis.id,
                            artifact_type=f"{method_name}_overlay",
                            method_name=method_name,
                            status="SUCCEEDED",
                            storage_key=art_key,
                            mime_type="image/png",
                            sha256=art_sha,
                            runtime_ms=res.runtime_ms,
                        )
                    )
                else:
                    db.add(
                        XaiArtifact(
                            organization_id=job.organization_id,
                            analysis_result_id=analysis.id,
                            artifact_type=f"{method_name}_overlay",
                            method_name=method_name,
                            status="FAILED",
                            storage_key=f"failed/{analysis.id}/{method_name}",
                            mime_type="image/png",
                            sha256="",
                            runtime_ms=res.runtime_ms,
                            error_message=res.error,
                        )
                    )

            db.add(
                LlmRun(
                    organization_id=job.organization_id,
                    analysis_result_id=analysis.id,
                    provider=llm_res.provider,
                    model_name=llm_res.model_name,
                    status=llm_res.status,
                    fallback_used=llm_res.fallback_used,
                    summary_payload=llm_res.payload,
                    latency_ms=llm_res.latency_ms,
                    error_code=llm_res.error_code,
                )
            )

            if policy_decision.review_required and scan.review_status == "NOT_REQUESTED":
                scan.review_status = "PENDING_REVIEW"

            job.status = "COMPLETED"
            job.lease_expires_at = None
            job.completed_at = datetime.now(timezone.utc)
            _emit_job_event(
                db,
                job,
                event_type="JOB_COMPLETED",
                stage="COMPLETED",
                status="COMPLETED",
                stages_completed=job.stages_total,
                payload={"analysis_id": str(analysis.id), "total_runtime_ms": total_ms},
            )
            return {"status": "COMPLETED", "analysis_id": str(analysis.id), "total_runtime_ms": total_ms}

        except (FileNotFoundError, ValueError) as exc:
            # Permanent validation/checkpoint error — do not retry endlessly
            job.status = "FAILED"
            job.lease_expires_at = None
            job.completed_at = datetime.now(timezone.utc)
            job.failure_code = "PERMANENT_EXECUTION_ERROR"
            job.failure_detail = str(exc)[:400]
            _emit_job_event(
                db,
                job,
                event_type="JOB_FAILED",
                stage="FAILED",
                status="FAILED",
                stages_completed=job.stages_completed,
                payload={"failure_code": job.failure_code},
            )
            return {"status": "FAILED", "error": job.failure_detail}

        except Exception as exc:
            if job.attempt_count < job.max_attempts:
                job.status = "RETRY_WAIT"
                job.lease_expires_at = None
                job.failure_code = "TRANSIENT_WORKER_ERROR"
                job.failure_detail = str(exc)[:400]
                db.add(
                    OutboxEvent(
                        aggregate_type="processing_job",
                        aggregate_id=job.id,
                        event_type="JOB_ENQUEUE_REQUESTED",
                        payload={"job_id": str(job.id), "correlation_id": correlation_id},
                        next_retry_at=datetime.now(timezone.utc) + timedelta(seconds=2 * job.attempt_count),
                    )
                )
                _emit_job_event(
                    db,
                    job,
                    event_type="JOB_RETRY_SCHEDULED",
                    stage="RETRY_WAIT",
                    status="RETRY_WAIT",
                    stages_completed=job.stages_completed,
                    payload={"attempt_count": job.attempt_count},
                )
                return {"status": "RETRY_WAIT", "error": job.failure_detail}

            job.status = "FAILED"
            job.lease_expires_at = None
            job.completed_at = datetime.now(timezone.utc)
            job.failure_code = "RETRY_EXHAUSTED"
            job.failure_detail = str(exc)[:400]
            _emit_job_event(
                db,
                job,
                event_type="JOB_FAILED",
                stage="FAILED",
                status="FAILED",
                stages_completed=job.stages_completed,
                payload={"failure_code": job.failure_code},
            )
            return {"status": "FAILED", "error": job.failure_detail}


@worker_ready.connect
def _on_worker_ready(**kwargs) -> None:
    start_worker_heartbeat_daemon()


@celery_app.task(name="eci_worker.process_scan_job")
def process_scan_job(job_id: str, correlation_id: str = "-") -> dict[str, Any]:
    return _execute_job_pipeline(uuid.UUID(job_id), correlation_id=correlation_id)
