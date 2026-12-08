"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest, ModelRegistryResponse } from "@/lib/api";

export default function ModelRegistryPage() {
  const { session } = useAuth();
  const [data, setData] = useState<ModelRegistryResponse | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const res = await apiRequest<ModelRegistryResponse>("/api/v1/models");
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load model registry.");
    }
  }, []);

  useEffect(() => {
    if (session) void load();
  }, [session, load]);

  async function handleActivate(modelId: string, versionTag: string) {
    if (!window.confirm(`Verify SHA-256 checksum and activate model ${versionTag} for new jobs?`)) {
      return;
    }
    setBusyId(modelId);
    setError(null);
    setMessage(null);
    try {
      const res = await apiRequest<{ version_tag: string; note: string }>(
        `/api/v1/models/${modelId}/activate`,
        { method: "POST" },
      );
      setMessage(`Activated ${res.version_tag}. ${res.note}`);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Activation failed.");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <AppShell
      title="Model Registry & Policy Versions"
      subtitle="Cryptographically pinned EfficientNet-B4 checkpoints, historical research provenance, and versioned reliability policies."
    >
      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}
      {message && (
        <div className="rounded-md border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs text-emerald-800">
          {message}
        </div>
      )}

      <Card title="Registered Model Versions">
        {!data ? (
          <p className="text-sm text-slate-500">Loading registered checkpoints...</p>
        ) : (
          <div className="space-y-4">
            {data.models.map((m) => (
              <div key={m.id} className="rounded-md border border-slate-200 p-4">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-slate-900">
                        {m.name} ({m.version_tag})
                      </span>
                      <StatusBadge status={m.is_active ? "ACTIVE" : m.validation_status} />
                    </div>
                    <div className="mt-1 font-mono text-xs text-slate-500">
                      Architecture: {m.architecture} · Preprocessing: {m.preprocessing_version}
                    </div>
                    <div className="mt-1 font-mono text-[11px] text-slate-500">
                      SHA-256: {m.checkpoint_sha256}
                    </div>
                  </div>
                  {session?.role === "admin" && !m.is_active && (
                    <button
                      type="button"
                      disabled={busyId === m.id}
                      onClick={() => void handleActivate(m.id, m.version_tag)}
                      className="rounded-md bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800 disabled:opacity-60"
                    >
                      {busyId === m.id ? "Verifying..." : "Verify & Activate"}
                    </button>
                  )}
                </div>

                {Object.keys(m.evaluation_provenance || {}).length > 0 && (
                  <div className="mt-3 rounded bg-slate-50 p-3 text-xs text-slate-600">
                    <span className="font-semibold text-slate-800">Recorded Evaluation Cohort (N=60):</span>{" "}
                    AUROC {String(m.evaluation_provenance.auroc ?? "--")} · F1{" "}
                    {String(m.evaluation_provenance.f1_score ?? "--")} · Mean ECI{" "}
                    {typeof m.evaluation_provenance.mean_eci === "number"
                      ? m.evaluation_provenance.mean_eci.toFixed(4)
                      : "--"}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card title="Versioned Policy Configurations">
        {!data ? (
          <p className="text-sm text-slate-500">Loading policy versions...</p>
        ) : (
          <div className="space-y-3">
            {data.policies.map((p) => (
              <div key={p.id} className="rounded-md border border-slate-200 p-4 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-900">
                    {p.policy_key} @ {p.version_tag}
                  </span>
                  <StatusBadge status={p.is_active ? "ACTIVE" : "REGISTERED"} />
                </div>
                <div className="mt-1 font-mono text-slate-600">
                  ECI low &lt; {p.eci_low_threshold} · ECI high &gt;= {p.eci_high_threshold} · Corner penalty &gt;={" "}
                  {p.corner_penalty_threshold} · Lung overlap &lt; {p.lung_overlap_min_threshold}
                </div>
                <p className="mt-1.5 text-slate-500">{p.notes}</p>
              </div>
            ))}
          </div>
        )}
      </Card>
    </AppShell>
  );
}
