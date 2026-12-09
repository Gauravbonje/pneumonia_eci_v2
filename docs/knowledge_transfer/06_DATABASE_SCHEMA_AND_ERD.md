# 06 — Database Engineering & Complete PostgreSQL Schema

Authoritative Source: `platform_shared/models.py` & `migrations/versions/c6484d91dbfd_initial_schema.py` (`17` tables). All timestamps use `TIMESTAMP WITH TIME ZONE` (`UTC`).

## 1. Entity Relationship Diagram (ERD)
```mermaid
erDiagram
    organizations ||--o{ memberships : "has (CASCADE)"
    users ||--o{ memberships : "holds (CASCADE)"
    users ||--o{ auth_sessions : "owns (CASCADE)"
    organizations ||--o{ auth_sessions : "scopes (CASCADE)"
    organizations ||--o{ scans : "isolates (CASCADE)"
    users ||--o{ scans : "uploads (RESTRICT)"
    scans ||--o{ processing_jobs : "executes (CASCADE)"
    users ||--o{ processing_jobs : "triggers (RESTRICT)"
    model_versions ||--o{ processing_jobs : "pinned (RESTRICT)"
    policy_versions ||--o{ processing_jobs : "pinned (RESTRICT)"
    processing_jobs ||--o{ job_events : "emits (CASCADE)"
    processing_jobs ||--o| analysis_results : "produces (uq_analysis_job)"
    scans ||--o{ analysis_results : "has (CASCADE)"
    analysis_results ||--o{ xai_artifacts : "stores (CASCADE)"
    analysis_results ||--o{ llm_runs : "narrates (CASCADE)"
    scans ||--o{ review_records : "reviewed_in (CASCADE)"
    analysis_results ||--o{ review_records : "evidenced_by (RESTRICT)"
    users ||--o{ review_records : "reviewed_by (RESTRICT)"
    organizations ||--o{ audit_events : "audits (SET NULL)"
```

## 2. Complete Table & Constraint Data Dictionary
1. **`organizations`**: `id` (UUID PK), `slug` (VARCHAR(64) UNIQUE), `name` (VARCHAR(160)), `is_active` (BOOL), `storage_quota_bytes` (BIGINT, default 512 MiB), `created_at` (TZ).
2. **`users`**: `id` (UUID PK), `phone_e164` (VARCHAR(24) UNIQUE indexed), `email` (VARCHAR(255) UNIQUE nullable), `full_name` (VARCHAR(160)), `password_hash` (TEXT Argon2id), `is_active` (BOOL), `phone_verified` (BOOL), `created_at`, `updated_at`.
3. **`memberships`**: `id` (UUID PK), `user_id` (FK `users.id` CASCADE), `organization_id` (FK `organizations.id` CASCADE), `role` (VARCHAR(32), CHECK `role IN ('operator','reviewer','admin')`), `is_active`, `created_at`, UNIQUE `(user_id, organization_id)`.
4. **`auth_sessions`**: `id` (UUID PK), `user_id` (FK CASCADE), `organization_id` (FK CASCADE), `token_hash` (VARCHAR(64) UNIQUE), `csrf_secret` (VARCHAR(64)), `ip_address`, `user_agent`, `expires_at`, `revoked_at` (nullable), `created_at`. Indexes on `token_hash` and `(user_id, organization_id)`.
5. **`otp_challenges`**: `id` (UUID PK), `phone_e164` (indexed), `provider_name`, `code_hash` (SHA-256), `attempt_count` (CHECK `>= 0`), `max_attempts` (5), `expires_at`, `consumed_at`, `created_at`.
6. **`model_versions`**: `id` (UUID PK), `name`, `version_tag` (UNIQUE pair `uq_model_name_version`), `architecture`, `checkpoint_relpath`, `checkpoint_sha256`, `preprocessing_version`, `class_mapping` (JSONB), `training_provenance` (JSONB), `evaluation_provenance` (JSONB), `validation_status` (CHECK `UNVALIDATED|VALIDATED|FAILED_VALIDATION`), `is_active` (BOOL), `activated_at`, `created_at`.
7. **`policy_versions`**: `id` (UUID PK), `policy_key`, `version_tag` (UNIQUE pair), `eci_version`, `eci_low_threshold`, `eci_high_threshold`, `corner_penalty_threshold`, `lung_overlap_min_threshold`, `require_all_four_methods`, `threshold_basis`, `notes` (TEXT), `is_active`, `created_at`.
8. **`scans`**: `id` (UUID PK), `organization_id` (FK CASCADE), `uploaded_by_user_id` (FK RESTRICT), `storage_key` (UNIQUE), `original_filename_sanitized`, `mime_type`, `file_size_bytes` (BIGINT), `width`, `height`, `image_sha256`, `review_status` (CHECK `NOT_REQUESTED|PENDING_REVIEW|IN_REVIEW|REVIEWED|REOPENED`), `review_version` (INT optimistic lock), `created_at`. Indexes: `(organization_id, created_at)`, `(organization_id, image_sha256)`.
9. **`processing_jobs`**: `id` (UUID PK), `organization_id` (FK), `scan_id` (FK), `created_by_user_id` (FK RESTRICT), `model_version_id` (FK RESTRICT), `policy_version_id` (FK RESTRICT), `status` (CHECK `QUEUED|PROCESSING|RETRY_WAIT|COMPLETED|FAILED|CANCELLED`), `current_stage`, `stages_completed`, `stages_total`, `fast_mode`, `xai_config_hash`, `cache_key` (indexed), `cache_hit`, `correlation_id`, `attempt_count` (`>=0`), `max_attempts` (`>=1`), `worker_id`, `lease_expires_at`, `failure_code`, `failure_detail`, `started_at`, `completed_at`, `created_at`. Indexes: `(organization_id, status)`, `(status, lease_expires_at)`.
10. **`job_events`**: `id` (BIGINT autoincrement PK), `job_id` (FK CASCADE), `organization_id` (UUID), `seq` (INT), `event_type`, `stage`, `status`, `payload` (JSONB), `created_at`. Index `(job_id, seq)`.
11. **`analysis_results`**: `id` (UUID PK), `organization_id` (FK), `scan_id` (FK), `job_id` (FK UNIQUE `uq_analysis_job`), `model_version_id` (FK), `policy_version_id` (FK), `cache_key`, `is_valid_for_cache`, `predicted_label`, `model_probability`, `device_used`, `lung_mask_source`, `eci_score`, `mean_iou`, `lung_overlap`, `corner_penalty`, `agreement`, `eci_breakdown` (JSONB), `method_runtime_ms` (JSONB), `policy_status`, `triggered_rules` (JSONB), `policy_explanation`, `total_runtime_ms`, `created_at`. Index `(cache_key, organization_id)`.
12. **`xai_artifacts`**: `id` (UUID PK), `organization_id`, `analysis_result_id` (FK CASCADE), `artifact_type`, `method_name`, `status`, `storage_key` (UNIQUE), `mime_type`, `sha256`, `runtime_ms`, `error_message`, `created_at`. Index `analysis_result_id`.
13. **`review_records`**: `id` (UUID PK), `organization_id`, `scan_id`, `analysis_result_id` (FK RESTRICT), `reviewer_user_id` (FK RESTRICT), `decision` (CHECK `AGREE_WITH_MODEL_OUTPUT|DISAGREE_WITH_MODEL_OUTPUT|EXPLANATION_UNRELIABLE|REANALYSIS_REQUESTED`), `explanation_quality`, `notes`, `review_version_snapshot`, `created_at`. Index `(organization_id, scan_id)`.
14. **`audit_events`**: `id` (BIGINT PK), `organization_id` (FK SET NULL), `actor_user_id` (FK SET NULL), `action` (indexed), `resource_type`, `resource_id`, `outcome`, `correlation_id`, `ip_address`, `details` (JSONB), `created_at`. Index `(organization_id, created_at)`.
15. **`outbox_events`**: `id` (UUID PK), `aggregate_type`, `aggregate_id`, `event_type`, `payload` (JSONB), `attempts`, `last_error`, `next_retry_at`, `published_at`, `created_at`. Index `(published_at, next_retry_at)`.
16. **`idempotency_keys`**: `id` (UUID PK), `organization_id`, `user_id`, `operation`, `key`, `request_fingerprint`, `response_status`, `response_body` (JSONB), `created_at`. UNIQUE `(organization_id, user_id, operation, key)`.
17. **`llm_runs`**: `id` (UUID PK), `organization_id`, `analysis_result_id` (FK CASCADE), `provider`, `model_name`, `status`, `fallback_used`, `summary_payload` (JSONB), `latency_ms`, `error_code`, `created_at`.

## 3. DB Constraints vs Application Enforcement & Schema Limitations
- **DB-enforced:** Role enum, Job status enum, Review status/decision enums, `uq_analysis_job` (prevents duplicate analysis rows on retry), `uq_idemp_scope`, `uq_membership_user_org`, FK cascades/restricts.
- **Application-enforced:** Tenant filtering (`organization_id`), CSRF verification, admin-vs-reviewer separation of duties, and optimistic version check (`scan.review_version == expected_version` inside `FOR UPDATE`).
- **Schema Limitations:** `outbox_events` and `idempotency_keys` grow monotonically without a scheduled retention purge job yet; PostgreSQL row-level security (RLS) is not enabled natively (enforced at SQLAlchemy repository/router layer instead).
