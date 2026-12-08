"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, ResearchNoticeBanner, StatusBadge } from "@/components/ui";
import { AnalysisResponse, apiRequest, artifactFullUrl, ScanDetailResponse } from "@/lib/api";

interface ReviewHistoryResponse {
  scan_id: string;
  filename: string;
  review_status: string;
  review_version: number;
  history: Array<{
    id: string;
    reviewer_name: string;
    decision: string;
    explanation_quality: string;
    notes: string;
    review_version_snapshot: number;
    created_at: string;
  }>;
}

export default function ReviewDetailWorkspacePage() {
  const params = useParams<{ id: string }>();
  const scanId = params.id;
  const { session } = useAuth();

  const [scan, setScan] = useState<ScanDetailResponse | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [reviewDetail, setReviewDetail] = useState<ReviewHistoryResponse | null>(null);
  const [decision, setDecision] = useState("EXPLANATION_UNRELIABLE");
  const [quality, setQuality] = useState("MISLEADING_OR_SHORTCUT");
  const [notes, setNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [s, a, rev] = await Promise.all([
        apiRequest<ScanDetailResponse>(`/api/v1/scans/${scanId}`),
        apiRequest<AnalysisResponse>(`/api/v1/scans/${scanId}/analysis`),
        apiRequest<ReviewHistoryResponse>(`/api/v1/reviews/${scanId}`),
      ]);
      setScan(s);
      setAnalysis(a);
      setReviewDetail(rev);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load review case.");
    }
  }, [scanId]);

  useEffect(() => {
    if (session && scanId) void loadAll();
  }, [session, scanId, loadAll]);

  async function handleSubmitReview(e: React.FormEvent) {
    e.preventDefault();
    if (!reviewDetail) return;
    setSubmitting(true);
    setError(null);
    setSuccessMsg(null);
    try {
      await apiRequest(`/api/v1/scans/${scanId}/reviews`, {
        method: "POST",
        body: JSON.stringify({
          decision,
          explanation_quality: quality,
          notes,
          expected_version: reviewDetail.review_version,
        }),
      });
      setNotes("");
      setSuccessMsg("Research review record persisted and audited.");
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit review.");
    } finally {
      setSubmitting(false);
    }
  }

  const canSubmit = session?.role === "reviewer";

  return (
    <AppShell
      title="Case Research Review Workspace"
      subtitle="Inspect evidence separately from model prediction; submit audited human review observations."
    >
      <ResearchNoticeBanner />

      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}
      {successMsg && (
        <div className="rounded-md border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs text-emerald-800">
          {successMsg}
        </div>
      )}

      {scan && analysis && reviewDetail && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="space-y-6 lg:col-span-7">
            <Card
              title={`Evidence Matrix: ${scan.filename}`}
              subtitle={`Model output preserved: ${analysis.predicted_label} (${(analysis.model_probability * 100).toFixed(1)}%) · ECI ${analysis.eci_score?.toFixed(4) ?? "N/A"}`}
              action={<StatusBadge status={reviewDetail.review_status} />}
            >
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                <div>
                  <div className="mb-1 text-[11px] font-medium text-slate-500">Original</div>
                  <img
                    src={artifactFullUrl(scan.raw_image_url)}
                    alt="Original scan"
                    className="aspect-square w-full rounded border border-slate-200 bg-slate-950 object-contain"
                  />
                </div>
                {analysis.artifacts
                  .filter((a) => a.status === "SUCCEEDED")
                  .map((art) => (
                    <div key={art.id}>
                      <div className="mb-1 text-[11px] font-medium text-slate-500">{art.artifact_type}</div>
                      <img
                        src={artifactFullUrl(art.url)}
                        alt={art.artifact_type}
                        className="aspect-square w-full rounded border border-slate-200 bg-slate-950 object-contain"
                      />
                    </div>
                  ))}
              </div>
              <p className="mt-4 text-xs text-slate-600">{analysis.policy_explanation}</p>
            </Card>
          </div>

          <div className="space-y-6 lg:col-span-5">
            <Card
              title="Submit Research Review"
              subtitle={`Optimistic lock version: v${reviewDetail.review_version}`}
            >
              {!canSubmit ? (
                <p className="text-xs text-slate-600">
                  Separation of duties enforced: only accounts with the <span className="font-mono">reviewer</span>{" "}
                  role may submit review decisions.
                </p>
              ) : (
                <form onSubmit={(e) => void handleSubmitReview(e)} className="space-y-4">
                  <div>
                    <label htmlFor="review-decision" className="block text-xs font-medium text-slate-700">
                      Review Decision
                    </label>
                    <select
                      id="review-decision"
                      value={decision}
                      onChange={(e) => setDecision(e.target.value)}
                      className="mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
                    >
                      <option value="AGREE_WITH_MODEL_OUTPUT">AGREE_WITH_MODEL_OUTPUT</option>
                      <option value="DISAGREE_WITH_MODEL_OUTPUT">DISAGREE_WITH_MODEL_OUTPUT</option>
                      <option value="EXPLANATION_UNRELIABLE">EXPLANATION_UNRELIABLE</option>
                      <option value="REANALYSIS_REQUESTED">REANALYSIS_REQUESTED</option>
                    </select>
                  </div>

                  <div>
                    <label htmlFor="exp-quality" className="block text-xs font-medium text-slate-700">
                      Explanation Quality Observation
                    </label>
                    <select
                      id="exp-quality"
                      value={quality}
                      onChange={(e) => setQuality(e.target.value)}
                      className="mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
                    >
                      <option value="ADEQUATE">ADEQUATE</option>
                      <option value="PARTIAL">PARTIAL</option>
                      <option value="MISLEADING_OR_SHORTCUT">MISLEADING_OR_SHORTCUT</option>
                      <option value="INSUFFICIENT">INSUFFICIENT</option>
                    </select>
                  </div>

                  <div>
                    <label htmlFor="review-notes" className="block text-xs font-medium text-slate-700">
                      Reviewer Notes
                    </label>
                    <textarea
                      id="review-notes"
                      rows={4}
                      required
                      minLength={5}
                      value={notes}
                      onChange={(e) => setNotes(e.target.value)}
                      placeholder="Document lung region focus, border artifacts, or disagreement observations..."
                      className="mt-1 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900"
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={submitting}
                    className="w-full rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-60"
                  >
                    {submitting ? "Recording Review..." : "Record Audited Review"}
                  </button>
                </form>
              )}
            </Card>

            <Card title={`Review History (${reviewDetail.history.length})`}>
              {reviewDetail.history.length === 0 ? (
                <p className="text-xs text-slate-500">No review decisions recorded for this scan yet.</p>
              ) : (
                <div className="space-y-3">
                  {reviewDetail.history.map((h) => (
                    <div key={h.id} className="rounded border border-slate-200 bg-slate-50 p-3 text-xs">
                      <div className="flex items-center justify-between font-semibold text-slate-900">
                        <span>{h.decision}</span>
                        <span className="font-mono text-[11px] text-slate-500">v{h.review_version_snapshot}</span>
                      </div>
                      <div className="mt-1 text-slate-600">{h.notes}</div>
                      <div className="mt-1.5 text-[11px] text-slate-500">
                        {h.reviewer_name} · {h.explanation_quality} · {new Date(h.created_at).toLocaleString()}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>
        </div>
      )}
    </AppShell>
  );
}
