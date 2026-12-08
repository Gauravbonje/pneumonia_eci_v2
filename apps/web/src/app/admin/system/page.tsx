"use client";

import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest, SystemMetricsResponse } from "@/lib/api";

export default function AdminSystemObservabilityPage() {
  const { session } = useAuth();
  const [metrics, setMetrics] = useState<SystemMetricsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    let active = true;
    async function load() {
      try {
        const res = await apiRequest<SystemMetricsResponse>("/api/v1/admin/metrics");
        if (active) setMetrics(res);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Failed to load system telemetry.");
      }
    }
    void load();
    const timer = setInterval(() => void load(), 5000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [session]);

  return (
    <AppShell
      title="System Observability Dashboard"
      subtitle="Live operational telemetry derived directly from PostgreSQL jobs, Redis heartbeats, and execution timings."
    >
      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}

      {!metrics ? (
        <Card title="Loading Telemetry">
          <p className="text-sm text-slate-500">Polling backend operational metrics...</p>
        </Card>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card title="AI Worker Status">
              <StatusBadge status={metrics.worker_alive ? "ACTIVE" : "OFFLINE"} />
              <p className="mt-2 font-mono text-[11px] text-slate-500">
                {metrics.worker_last_heartbeat
                  ? `Heartbeat: ${new Date(metrics.worker_last_heartbeat).toLocaleTimeString()}`
                  : "No active worker heartbeat"}
              </p>
            </Card>
            <Card title="Queue & Outbox">
              <div className="text-2xl font-semibold text-slate-900">{metrics.queue_depth}</div>
              <p className="mt-1 text-xs text-slate-500">
                Redis {metrics.redis_connected ? "connected" : "down"} · Outbox pending {metrics.outbox_pending}
              </p>
            </Card>
            <Card title="Cache Hit Rate">
              <div className="text-2xl font-semibold text-slate-900">
                {(metrics.cache_hit_rate * 100).toFixed(1)}%
              </div>
              <p className="mt-1 text-xs text-slate-500">{metrics.cache_hits} version-isolated hits</p>
            </Card>
            <Card title="Measured Runtime (p50 / p95)">
              <div className="font-mono text-xl font-semibold text-slate-900">
                {metrics.runtime_ms_p50 ?? "--"} / {metrics.runtime_ms_p95 ?? "--"} ms
              </div>
              <p className="mt-1 text-xs text-slate-500">Completed jobs only</p>
            </Card>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card title="Job Status Distribution">
              <div className="space-y-2 text-xs">
                {Object.entries(metrics.job_counts).length === 0 ? (
                  <p className="text-slate-500">No jobs recorded yet.</p>
                ) : (
                  Object.entries(metrics.job_counts).map(([status, count]) => (
                    <div key={status} className="flex items-center justify-between border-b border-slate-100 py-1.5">
                      <StatusBadge status={status} />
                      <span className="font-mono font-semibold text-slate-900">{count}</span>
                    </div>
                  ))
                )}
              </div>
            </Card>

            <Card
              title="Optional LLM Evidence Adapter"
              subtitle={`Configured: ${metrics.llm_enabled ? "ENABLED" : "DISABLED (deterministic template active)"}`}
            >
              <div className="space-y-2 text-xs">
                {Object.entries(metrics.llm_stats).length === 0 ? (
                  <p className="text-slate-500">No LLM summary runs recorded yet.</p>
                ) : (
                  Object.entries(metrics.llm_stats).map(([status, count]) => (
                    <div key={status} className="flex items-center justify-between border-b border-slate-100 py-1.5">
                      <span className="font-mono text-slate-700">{status}</span>
                      <span className="font-mono font-semibold text-slate-900">{count}</span>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        </>
      )}
    </AppShell>
  );
}
