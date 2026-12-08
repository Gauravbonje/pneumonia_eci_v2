/**
 * Typed API client for ECI TrustOps backend using HttpOnly cookies and CSRF protection.
 * Zero tokens stored in localStorage; zero secrets in frontend environment.
 */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8000";

export type UserRole = "operator" | "reviewer" | "admin";

export interface AuthSessionResponse {
  user: {
    id: string;
    phone_e164: string;
    full_name: string;
    phone_verified: boolean;
  };
  organization: {
    id: string;
    slug: string;
    name: string;
  };
  role: UserRole;
  csrf_token: string;
  expires_at?: string;
}

export interface ScanListItem {
  id: string;
  filename: string;
  width: number;
  height: number;
  review_status: string;
  created_at: string;
  latest_job: {
    id: string;
    status: string;
    current_stage: string;
    cache_hit: boolean;
  } | null;
  latest_analysis: {
    predicted_label: string;
    model_probability: number;
    eci_score: number | null;
    policy_status: string;
  } | null;
}

export interface JobEventItem {
  id?: number;
  seq: number;
  event_type: string;
  stage: string;
  status: string;
  stages_completed?: number;
  stages_total?: number;
  payload: Record<string, unknown>;
  created_at: string;
}

export interface JobItem {
  id: string;
  scan_id: string;
  status: string;
  current_stage: string;
  stages_completed: number;
  stages_total: number;
  stage_progress_pct: number;
  fast_mode: boolean;
  cache_hit: boolean;
  attempt_count: number;
  max_attempts: number;
  worker_id: string | null;
  failure_code: string | null;
  failure_detail: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  events?: JobEventItem[];
}

export interface ScanDetailResponse {
  id: string;
  filename: string;
  mime_type: string;
  file_size_bytes: number;
  width: number;
  height: number;
  image_sha256: string;
  review_status: string;
  review_version: number;
  raw_image_url: string;
  created_at: string;
  latest_job: {
    id: string;
    status: string;
    current_stage: string;
    stages_completed: number;
    stages_total: number;
    cache_hit: boolean;
    failure_code: string | null;
    failure_detail: string | null;
  } | null;
  reviews: Array<{
    id: string;
    decision: string;
    explanation_quality: string;
    notes: string;
    created_at: string;
  }>;
}

export interface AnalysisResponse {
  analysis_id: string;
  scan_id: string;
  job_id: string;
  predicted_label: string;
  model_probability: number;
  device_used: string;
  lung_mask_source: string;
  eci_score: number | null;
  mean_iou: number | null;
  lung_overlap: number | null;
  corner_penalty: number | null;
  agreement: number | null;
  eci_breakdown: {
    pairwise_ious?: Record<string, number>;
    pairwise_ssims?: Record<string, number>;
    lung_overlaps?: Record<string, number>;
    corner_penalties?: Record<string, number>;
    method_status?: Record<string, string>;
  };
  method_runtime_ms: Record<string, number>;
  policy_status: string;
  triggered_rules: Array<{ rule_id: string; severity: string; description: string }>;
  policy_explanation: string;
  total_runtime_ms: number;
  model_version: {
    id: string;
    name: string;
    version_tag: string;
    architecture: string;
    checkpoint_sha256: string;
  } | null;
  policy_version: {
    id: string;
    policy_key: string;
    version_tag: string;
    eci_low_threshold: number;
    corner_penalty_threshold: number;
  } | null;
  artifacts: Array<{
    id: string;
    artifact_type: string;
    method_name: string | null;
    status: string;
    runtime_ms: number | null;
    url: string;
  }>;
  evidence_summary: {
    provider: string;
    model_name: string;
    status: string;
    fallback_used: boolean;
    latency_ms: number;
    payload: {
      executive_audit_note: string;
      consensus_observation: string;
      shortcut_risk_observation: string;
      recommended_review_focus: string;
    };
  } | null;
  governance_notice: string;
}

export interface ReviewQueueItem {
  scan_id: string;
  filename: string;
  review_status: string;
  review_version: number;
  created_at: string;
  analysis: {
    analysis_id: string;
    predicted_label: string;
    model_probability: number;
    eci_score: number | null;
    corner_penalty: number | null;
    lung_overlap: number | null;
    policy_status: string;
  } | null;
}

export interface ModelRegistryResponse {
  models: Array<{
    id: string;
    name: string;
    version_tag: string;
    architecture: string;
    checkpoint_relpath: string;
    checkpoint_sha256: string;
    preprocessing_version: string;
    class_mapping: Record<string, string>;
    training_provenance: Record<string, unknown>;
    evaluation_provenance: Record<string, unknown>;
    validation_status: string;
    is_active: boolean;
    activated_at: string | null;
  }>;
  policies: Array<{
    id: string;
    policy_key: string;
    version_tag: string;
    eci_version: string;
    eci_low_threshold: number;
    eci_high_threshold: number;
    corner_penalty_threshold: number;
    lung_overlap_min_threshold: number;
    require_all_four_methods: boolean;
    threshold_basis: string;
    notes: string;
    is_active: boolean;
  }>;
}

export interface SystemMetricsResponse {
  organization_id: string;
  total_scans: number;
  pending_reviews: number;
  job_counts: Record<string, number>;
  queue_depth: number;
  outbox_pending: number;
  cache_hits: number;
  cache_hit_rate: number;
  runtime_ms_p50: number | null;
  runtime_ms_p95: number | null;
  redis_connected: boolean;
  worker_alive: boolean;
  worker_last_heartbeat: string | null;
  llm_stats: Record<string, number>;
  llm_enabled: boolean;
}

export class ApiClientError extends Error {
  status: number;
  errorCode: string;

  constructor(status: number, errorCode: string, message: string) {
    super(message);
    this.status = status;
    this.errorCode = errorCode;
  }
}

let cachedCsrfToken: string | null = null;

export function setCsrfToken(token: string | null): void {
  cachedCsrfToken = token;
}

export function getCsrfToken(): string | null {
  return cachedCsrfToken;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers || {});
  const method = (options.method || "GET").toUpperCase();
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method) && cachedCsrfToken) {
    headers.set("X-CSRF-Token", cachedCsrfToken);
  }
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    let errorCode = `HTTP_${res.status}`;
    try {
      const errBody = (await res.json()) as { detail?: string; error_code?: string };
      if (errBody.detail) detail = errBody.detail;
      if (errBody.error_code) errorCode = errBody.error_code;
    } catch {
      // ignore non-json error bodies
    }
    throw new ApiClientError(res.status, errorCode, detail);
  }

  return (await res.json()) as T;
}

export function artifactFullUrl(relPath: string): string {
  if (relPath.startsWith("http://") || relPath.startsWith("https://")) {
    return relPath;
  }
  return `${API_BASE_URL}${relPath}`;
}
