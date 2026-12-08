"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest, JobItem } from "@/lib/api";

export default function JobsPage() {
  const { session } = useAuth();
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadJobs = useCallback(async () => {
    try {
      const res = await apiRequest<{ items: JobItem[] }>("/api/v1/jobs?limit=50&offset=0");
      setJobs(res.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load jobs.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!session) return;
    void loadJobs();
    const timer = setInterval(() => {
      void loadJobs();
    }, 4000);
    return () => clearInterval(timer);
  }, [session, loadJobs]);

  async function handleAction(jobId: string, action: "retry" | "cancel") {
    setBusyId(jobId);
    setError(null);
    try {
      await apiRequest(`/api/v1/jobs/${jobId}/${action}`, { method: "POST" });
      await loadJobs();
    } catch (err) {
      setError(err instanceof Error ? err.message : `Failed to ${action} job.`);
    } finally {
      setBusyId(null);
    }
  }

  return (
    <AppShell
      title="Asynchronous Processing Jobs"
      subtitle="Redis queue execution, attempt tracking, cache hit telemetry, and authorized retry/cancel controls."
    >
      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}

      <Card title="Job Queue & Execution History" subtitle="Auto-refreshes every 4 seconds.">
        {loading ? (
          <p className="text-sm text-slate-500">Loading jobs...</p>
        ) : jobs.length === 0 ? (
          <p className="text-sm text-slate-500">No asynchronous processing jobs yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2.5 pr-4">Job ID</th>
                  <th className="py-2.5 pr-4">Status</th>
                  <th className="py-2.5 pr-4">Current Stage</th>
                  <th className="py-2.5 pr-4">Progress</th>
                  <th className="py-2.5 pr-4">Attempts</th>
                  <th className="py-2.5 pr-4">Cache</th>
                  <th className="py-2.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {jobs.map((job) => (
                  <tr key={job.id}>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-800">
                      <Link href={`/scans/${job.scan_id}`} className="hover:underline">
                        {job.id.slice(0, 12)}
                      </Link>
                    </td>
                    <td className="py-3 pr-4">
                      <StatusBadge status={job.status} />
                    </td>
                    <td className="py-3 pr-4 text-xs text-slate-700">{job.current_stage}</td>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-600">
                      {job.stages_completed}/{job.stages_total} ({job.stage_progress_pct}%)
                    </td>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-600">
                      {job.attempt_count}/{job.max_attempts}
                    </td>
                    <td className="py-3 pr-4 text-xs text-slate-600">
                      {job.cache_hit ? "Hit" : "Compute"}
                    </td>
                    <td className="py-3 text-right space-x-2">
                      {job.status === "FAILED" && (
                        <button
                          type="button"
                          disabled={busyId === job.id}
                          onClick={() => void handleAction(job.id, "retry")}
                          className="rounded border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-800 hover:bg-slate-100"
                        >
                          Retry
                        </button>
                      )}
                      {(job.status === "QUEUED" || job.status === "RETRY_WAIT") && (
                        <button
                          type="button"
                          disabled={busyId === job.id}
                          onClick={() => void handleAction(job.id, "cancel")}
                          className="rounded border border-rose-300 px-2.5 py-1 text-xs font-medium text-rose-800 hover:bg-rose-50"
                        >
                          Cancel
                        </button>
                      )}
                      <Link
                        href={`/scans/${job.scan_id}`}
                        className="text-xs font-medium text-slate-900 hover:underline"
                      >
                        Scan
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </AppShell>
  );
}
