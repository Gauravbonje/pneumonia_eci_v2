"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, ResearchNoticeBanner, StatusBadge } from "@/components/ui";
import { apiRequest, JobItem, ScanListItem } from "@/lib/api";

export default function DashboardPage() {
  const { session } = useAuth();
  const [scans, setScans] = useState<ScanListItem[]>([]);
  const [totalScans, setTotalScans] = useState(0);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const [scanRes, jobRes] = await Promise.all([
          apiRequest<{ total: number; items: ScanListItem[] }>("/api/v1/scans?limit=8&offset=0"),
          apiRequest<{ total: number; items: JobItem[] }>("/api/v1/jobs?limit=8&offset=0"),
        ]);
        if (!active) return;
        setScans(scanRes.items);
        setTotalScans(scanRes.total);
        setJobs(jobRes.items);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load dashboard data.");
      } finally {
        if (active) setLoading(false);
      }
    }
    if (session) void load();
    return () => {
      active = false;
    };
  }, [session]);

  const activeJobs = jobs.filter((j) => ["QUEUED", "PROCESSING", "RETRY_WAIT"].includes(j.status)).length;
  const failedJobs = jobs.filter((j) => j.status === "FAILED").length;
  const pendingReviews = scans.filter((s) =>
    ["PENDING_REVIEW", "IN_REVIEW", "REOPENED"].includes(s.review_status),
  ).length;

  return (
    <AppShell
      title="Operations Overview"
      subtitle="Live organization workspace summary for asynchronous radiograph auditing and research review."
    >
      <ResearchNoticeBanner />

      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card title="Organization Scans">
          <div className="text-2xl font-semibold text-slate-900">{loading ? "--" : totalScans}</div>
          <p className="mt-1 text-xs text-slate-500">Scoped to {session?.organization.slug}</p>
        </Card>
        <Card title="Active Jobs (Recent Window)">
          <div className="text-2xl font-semibold text-slate-900">{loading ? "--" : activeJobs}</div>
          <p className="mt-1 text-xs text-slate-500">Queued, processing, or retry wait</p>
        </Card>
        <Card title="Flagged for Review (Recent)">
          <div className="text-2xl font-semibold text-slate-900">{loading ? "--" : pendingReviews}</div>
          <p className="mt-1 text-xs text-slate-500">Policy-escalated cases awaiting human audit</p>
        </Card>
        <Card title="Failed Jobs (Recent)">
          <div className="text-2xl font-semibold text-slate-900">{loading ? "--" : failedJobs}</div>
          <p className="mt-1 text-xs text-slate-500">Available for authorized retry inspection</p>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card
          title="Recent Scans"
          subtitle="Latest chest radiograph submissions within your tenant."
          action={
            <Link
              href="/scans/new"
              className="rounded-md bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800"
            >
              Upload Scan
            </Link>
          }
        >
          {loading ? (
            <p className="text-sm text-slate-500">Loading scans...</p>
          ) : scans.length === 0 ? (
            <p className="text-sm text-slate-500">
              No scans uploaded yet for this organization. Use Upload Scan to queue the first analysis.
            </p>
          ) : (
            <div className="divide-y divide-slate-100">
              {scans.map((s) => (
                <div key={s.id} className="flex items-center justify-between py-2.5 text-sm">
                  <div>
                    <Link href={`/scans/${s.id}`} className="font-medium text-slate-900 hover:underline">
                      {s.filename}
                    </Link>
                    <div className="text-xs text-slate-500">
                      {s.latest_analysis
                        ? `${s.latest_analysis.predicted_label} (${(s.latest_analysis.model_probability * 100).toFixed(1)}%) · ECI ${s.latest_analysis.eci_score?.toFixed(3) ?? "N/A"}`
                        : s.latest_job?.current_stage || "Queued"}
                    </div>
                  </div>
                  <StatusBadge status={s.latest_analysis?.policy_status || s.latest_job?.status || s.review_status} />
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card
          title="Recent Processing Jobs"
          subtitle="Asynchronous worker execution log."
          action={
            <Link href="/jobs" className="text-xs font-medium text-slate-700 hover:underline">
              View all jobs
            </Link>
          }
        >
          {loading ? (
            <p className="text-sm text-slate-500">Loading jobs...</p>
          ) : jobs.length === 0 ? (
            <p className="text-sm text-slate-500">No processing jobs recorded yet.</p>
          ) : (
            <div className="divide-y divide-slate-100">
              {jobs.map((j) => (
                <div key={j.id} className="flex items-center justify-between py-2.5 text-sm">
                  <div>
                    <Link href={`/scans/${j.scan_id}`} className="font-mono text-xs text-slate-800 hover:underline">
                      {j.id.slice(0, 8)}...
                    </Link>
                    <div className="text-xs text-slate-500">
                      {j.current_stage} ({j.stages_completed}/{j.stages_total})
                      {j.cache_hit ? " · Cache hit" : ""}
                    </div>
                  </div>
                  <StatusBadge status={j.status} />
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
