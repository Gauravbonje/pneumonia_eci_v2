"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { UploadCloud } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Card, ResearchNoticeBanner, StatusBadge } from "@/components/ui";
import { API_BASE_URL, apiRequest, JobEventItem, JobItem } from "@/lib/api";

interface UploadAck {
  scan_id: string;
  job_id: string;
  status: string;
  model_version: string;
  policy_version: string;
}

export default function UploadScanPage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [fastMode, setFastMode] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeJob, setActiveJob] = useState<JobItem | null>(null);
  const [events, setEvents] = useState<JobEventItem[]>([]);
  const [sseConnected, setSseConnected] = useState(false);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    return () => {
      esRef.current?.close();
    };
  }, []);

  function attachSse(jobId: string) {
    esRef.current?.close();
    const es = new EventSource(`${API_BASE_URL}/api/v1/jobs/${jobId}/events`, {
      withCredentials: true,
    });
    esRef.current = es;
    setSseConnected(true);

    const handleStageEvent = (rawEvent: MessageEvent<string>) => {
      try {
        const parsed = JSON.parse(rawEvent.data) as JobEventItem;
        setEvents((prev) => {
          if (prev.some((e) => e.seq === parsed.seq)) return prev;
          return [...prev, parsed];
        });
        setActiveJob((prev) =>
          prev
            ? {
                ...prev,
                status: parsed.status,
                current_stage: parsed.stage,
                stages_completed: parsed.stages_completed ?? prev.stages_completed,
                stages_total: parsed.stages_total ?? prev.stages_total,
                stage_progress_pct: Math.round(
                  ((parsed.stages_completed ?? prev.stages_completed) /
                    Math.max(1, parsed.stages_total ?? prev.stages_total)) *
                    100,
                ),
              }
            : prev,
        );
      } catch {
        // ignore malformed heartbeat
      }
    };

    const eventNames = [
      "JOB_ACCEPTED",
      "PROCESSING_STARTED",
      "PREPROCESSING_COMPLETED",
      "MODEL_INFERENCE_COMPLETED",
      "LUNG_MASK_COMPLETED",
      "XAI_METHODS_COMPLETED",
      "ECI_COMPLETED",
      "POLICY_EVALUATED",
      "JOB_COMPLETED",
      "JOB_FAILED",
      "JOB_RETRY_SCHEDULED",
    ];
    for (const evName of eventNames) {
      es.addEventListener(evName, handleStageEvent as EventListener);
    }

    es.addEventListener("STREAM_END", () => {
      setSseConnected(false);
      es.close();
      void apiRequest<JobItem>(`/api/v1/jobs/${jobId}`).then((full) => {
        setActiveJob(full);
      });
    });

    es.onerror = () => {
      setSseConnected(false);
    };
  }

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedFile) {
      setError("Select a JPEG or PNG radiograph file first.");
      return;
    }

    setError(null);
    setUploading(true);
    setEvents([]);

    try {
      const form = new FormData();
      form.append("file", selectedFile);
      form.append("fast_mode", String(fastMode));
      const idempKey =
        typeof crypto !== "undefined" && "randomUUID" in crypto
          ? crypto.randomUUID()
          : `${Date.now()}-${Math.random()}`;

      const ack = await apiRequest<UploadAck>("/api/v1/scans", {
        method: "POST",
        headers: { "Idempotency-Key": idempKey },
        body: form,
      });

      const initialJob = await apiRequest<JobItem>(`/api/v1/jobs/${ack.job_id}`);
      setActiveJob(initialJob);
      setEvents(initialJob.events || []);
      attachSse(ack.job_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  }

  return (
    <AppShell
      title="Upload & Queue Radiograph Analysis"
      subtitle="Validated private ingestion with asynchronous Redis dispatch and live SSE progress tracking."
    >
      <ResearchNoticeBanner />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card
          title="Radiograph Submission"
          subtitle="Accepted formats: JPEG or PNG up to 15 MB (max 25M decoded pixels)."
        >
          <form onSubmit={(e) => void handleUpload(e)} className="space-y-4">
            <label
              htmlFor="scan-file"
              className="flex cursor-pointer flex-col items-center justify-center rounded-md border border-dashed border-slate-300 bg-slate-50 px-6 py-8 text-center hover:border-slate-500"
            >
              <UploadCloud className="h-7 w-7 text-slate-500" />
              <span className="mt-2 text-sm font-medium text-slate-900">
                {selectedFile ? selectedFile.name : "Choose chest radiograph image"}
              </span>
              <span className="mt-1 text-xs text-slate-500">
                {selectedFile
                  ? `${(selectedFile.size / 1024).toFixed(1)} KB`
                  : "Stored privately using UUID keys; never exposed statically"}
              </span>
              <input
                id="scan-file"
                type="file"
                accept="image/jpeg,image/png,.jpg,.jpeg,.png"
                className="sr-only"
                onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
              />
            </label>

            <div className="flex items-start gap-2.5 rounded-md border border-slate-200 p-3">
              <input
                id="fast-mode"
                type="checkbox"
                checked={fastMode}
                onChange={(e) => setFastMode(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-slate-300"
              />
              <label htmlFor="fast-mode" className="text-xs text-slate-700">
                <span className="font-semibold text-slate-900">Fast XAI Protocol</span> (15 IG steps, 4 SHAP
                samples, 50 LIME perturbations; uncheck for full 30/8/80 research sampling)
              </label>
            </div>

            {error && (
              <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-800">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={uploading}
              className="w-full rounded-md bg-slate-900 px-4 py-2.5 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-60"
            >
              {uploading ? "Validating & Enqueuing..." : "Submit Asynchronous Analysis Job"}
            </button>
          </form>
        </Card>

        <Card
          title="Live Asynchronous Job Progress"
          subtitle={sseConnected ? "Connected via Server-Sent Events (stage-based progress)" : "Awaiting submission"}
          action={activeJob ? <StatusBadge status={activeJob.status} /> : null}
        >
          {!activeJob ? (
            <p className="text-sm text-slate-500">
              Submit a radiograph to monitor live worker execution stages via SSE without blocking HTTP requests.
            </p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between text-xs text-slate-600">
                <span>
                  Stage-based progress: {activeJob.stages_completed}/{activeJob.stages_total} stages (
                  {activeJob.stage_progress_pct}%)
                </span>
                <span className="font-mono">{activeJob.id.slice(0, 8)}</span>
              </div>
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full bg-slate-900 transition-all"
                  style={{ width: `${activeJob.stage_progress_pct}%` }}
                />
              </div>

              <div className="max-h-56 space-y-1.5 overflow-y-auto rounded-md border border-slate-200 bg-slate-50 p-3 text-xs">
                {events.map((ev) => (
                  <div key={ev.seq} className="flex items-center justify-between gap-2">
                    <span className="font-mono text-slate-800">
                      #{ev.seq} {ev.event_type}
                    </span>
                    <span className="text-slate-500">{ev.status}</span>
                  </div>
                ))}
              </div>

              {activeJob.status === "COMPLETED" && (
                <Link
                  href={`/scans/${activeJob.scan_id}`}
                  className="inline-flex w-full items-center justify-center rounded-md bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800"
                >
                  Open Complete XAI & ECI Analysis Workspace
                </Link>
              )}

              {activeJob.status === "FAILED" && (
                <div className="rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-800">
                  {activeJob.failure_code}: {activeJob.failure_detail}
                </div>
              )}
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
