"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, ResearchNoticeBanner, StatusBadge } from "@/components/ui";
import { AnalysisResponse, apiRequest, artifactFullUrl, ScanDetailResponse } from "@/lib/api";

export default function ScanAnalysisWorkspacePage() {
  const params = useParams<{ id: string }>();
  const scanId = params.id;
  const { session } = useAuth();

  const [scan, setScan] = useState<ScanDetailResponse | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [selectedArtifactId, setSelectedArtifactId] = useState<string>("");
  const [overlayOpacity, setOverlayOpacity] = useState<number>(85);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const scanData = await apiRequest<ScanDetailResponse>(`/api/v1/scans/${scanId}`);
        if (!active) return;
        setScan(scanData);
        try {
          const analysisData = await apiRequest<AnalysisResponse>(`/api/v1/scans/${scanId}/analysis`);
          if (!active) return;
          setAnalysis(analysisData);
          const firstOverlay = analysisData.artifacts.find((a) => a.status === "SUCCEEDED");
          if (firstOverlay) setSelectedArtifactId(firstOverlay.id);
        } catch {
          if (active) setAnalysis(null);
        }
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Failed to load scan details.");
      } finally {
        if (active) setLoading(false);
      }
    }
    if (session && scanId) void load();
    return () => {
      active = false;
    };
  }, [session, scanId]);

  const activeArtifact = analysis?.artifacts.find((a) => a.id === selectedArtifactId) || null;

  return (
    <AppShell
      title="AI Explanation & Reliability Workspace"
      subtitle="Multi-method attribution inspection, anatomical lung mask grounding, and deterministic ECI policy output."
    >
      <ResearchNoticeBanner />

      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          {error}
        </div>
      )}

      {loading || !scan ? (
        <Card title="Loading Scan Workspace">
          <p className="text-sm text-slate-500">Retrieving authorized scan metadata and artifacts...</p>
        </Card>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            <Card title="Model Output">
              <div className="text-xl font-semibold text-slate-900">
                {analysis ? analysis.predicted_label : scan.latest_job?.status || "PENDING"}
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {analysis
                  ? `Estimated probability: ${(analysis.model_probability * 100).toFixed(2)}%`
                  : scan.latest_job?.current_stage}
              </p>
            </Card>
            <Card title="Composite ECI v2">
              <div className="font-mono text-xl font-semibold text-slate-900">
                {analysis?.eci_score !== null && analysis?.eci_score !== undefined
                  ? analysis.eci_score.toFixed(4)
                  : "--"}
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {analysis
                  ? `IoU ${analysis.mean_iou?.toFixed(3)} · LO ${analysis.lung_overlap?.toFixed(3)}`
                  : "Awaiting completion"}
              </p>
            </Card>
            <Card title="Corner Penalty (CP)">
              <div className="font-mono text-xl font-semibold text-slate-900">
                {analysis?.corner_penalty !== null && analysis?.corner_penalty !== undefined
                  ? analysis.corner_penalty.toFixed(4)
                  : "--"}
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {analysis ? `Mask source: ${analysis.lung_mask_source}` : "Peripheral border attribution"}
              </p>
            </Card>
            <Card title="Policy & Review State">
              <div className="flex flex-wrap gap-2">
                {analysis && <StatusBadge status={analysis.policy_status} />}
                <StatusBadge status={scan.review_status} />
              </div>
              {(session?.role === "reviewer" || session?.role === "admin") && analysis && (
                <Link
                  href={`/reviews/${scan.id}`}
                  className="mt-3 inline-block text-xs font-semibold text-slate-900 hover:underline"
                >
                  Open Human Review Workspace &rarr;
                </Link>
              )}
            </Card>
          </div>

          {analysis && (
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
              <div className="lg:col-span-7">
                <Card
                  title="Visual Attribution & Lung Mask Comparison"
                  subtitle={`File: ${scan.filename} (${scan.width}x${scan.height}) · Runtime: ${analysis.total_runtime_ms} ms on ${analysis.device_used}`}
                >
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    <div>
                      <div className="mb-1.5 text-xs font-medium text-slate-600">Original Radiograph</div>
                      <img
                        src={artifactFullUrl(scan.raw_image_url)}
                        alt="Original uploaded radiograph"
                        className="aspect-square w-full rounded-md border border-slate-200 bg-slate-950 object-contain"
                      />
                    </div>
                    <div>
                      <div className="mb-1.5 flex items-center justify-between text-xs font-medium text-slate-600">
                        <span>{activeArtifact ? activeArtifact.artifact_type : "Attribution View"}</span>
                        <span>Opacity: {overlayOpacity}%</span>
                      </div>
                      <div className="relative aspect-square w-full overflow-hidden rounded-md border border-slate-200 bg-slate-950">
                        <img
                          src={artifactFullUrl(scan.raw_image_url)}
                          alt="Base radiograph under overlay"
                          className="absolute inset-0 h-full w-full object-contain"
                        />
                        {activeArtifact && activeArtifact.status === "SUCCEEDED" && (
                          <img
                            src={artifactFullUrl(activeArtifact.url)}
                            alt={activeArtifact.artifact_type}
                            style={{ opacity: overlayOpacity / 100 }}
                            className="relative h-full w-full object-contain"
                          />
                        )}
                      </div>
                    </div>
                  </div>

                  <div className="mt-4 space-y-3">
                    <div className="flex flex-wrap gap-2">
                      {analysis.artifacts.map((art) => (
                        <button
                          key={art.id}
                          type="button"
                          disabled={art.status !== "SUCCEEDED"}
                          onClick={() => setSelectedArtifactId(art.id)}
                          className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
                            selectedArtifactId === art.id
                              ? "border-slate-900 bg-slate-900 text-white"
                              : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50 disabled:opacity-50"
                          }`}
                        >
                          {art.artifact_type} ({art.runtime_ms ?? 0}ms)
                        </button>
                      ))}
                    </div>

                    <div>
                      <label htmlFor="opacity-slider" className="block text-xs font-medium text-slate-600">
                        Overlay Opacity ({overlayOpacity}%)
                      </label>
                      <input
                        id="opacity-slider"
                        type="range"
                        min={15}
                        max={100}
                        value={overlayOpacity}
                        onChange={(e) => setOverlayOpacity(Number(e.target.value))}
                        className="mt-1 w-full accent-slate-900"
                      />
                    </div>
                  </div>
                </Card>
              </div>

              <div className="space-y-6 lg:col-span-5">
                <Card
                  title="Deterministic Policy Evaluation"
                  subtitle={
                    analysis.policy_version
                      ? `${analysis.policy_version.policy_key} @ ${analysis.policy_version.version_tag}`
                      : undefined
                  }
                >
                  <p className="text-xs leading-relaxed text-slate-700">{analysis.policy_explanation}</p>
                  <div className="mt-3 space-y-2">
                    {analysis.triggered_rules.map((rule) => (
                      <div key={rule.rule_id} className="rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs">
                        <div className="flex items-center justify-between font-semibold text-slate-900">
                          <span>{rule.rule_id}</span>
                          <span className="font-mono text-[11px] text-slate-500">{rule.severity}</span>
                        </div>
                        <p className="mt-0.5 text-slate-600">{rule.description}</p>
                      </div>
                    ))}
                  </div>
                </Card>

                {analysis.evidence_summary && (
                  <Card
                    title="Evidence Summary"
                    subtitle={`Provider: ${analysis.evidence_summary.provider} · Status: ${analysis.evidence_summary.status}`}
                  >
                    <dl className="space-y-2.5 text-xs">
                      <div>
                        <dt className="font-semibold text-slate-900">Executive Audit Note</dt>
                        <dd className="text-slate-600">{analysis.evidence_summary.payload.executive_audit_note}</dd>
                      </div>
                      <div>
                        <dt className="font-semibold text-slate-900">Consensus Observation</dt>
                        <dd className="text-slate-600">{analysis.evidence_summary.payload.consensus_observation}</dd>
                      </div>
                      <div>
                        <dt className="font-semibold text-slate-900">Shortcut Risk Observation</dt>
                        <dd className="text-slate-600">
                          {analysis.evidence_summary.payload.shortcut_risk_observation}
                        </dd>
                      </div>
                      <div>
                        <dt className="font-semibold text-slate-900">Recommended Review Focus</dt>
                        <dd className="text-slate-600">
                          {analysis.evidence_summary.payload.recommended_review_focus}
                        </dd>
                      </div>
                    </dl>
                  </Card>
                )}

                <Card title="Pinned Provenance & Pairwise IoU">
                  <div className="space-y-1.5 text-xs text-slate-600">
                    <div>
                      <span className="font-medium text-slate-900">Model:</span>{" "}
                      {analysis.model_version?.name} ({analysis.model_version?.version_tag})
                    </div>
                    <div className="truncate font-mono text-[11px]">
                      SHA-256: {analysis.model_version?.checkpoint_sha256}
                    </div>
                  </div>
                  <div className="mt-3 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500">
                          <th className="py-1">Pair</th>
                          <th className="py-1 text-right">Spatial IoU</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {Object.entries(analysis.eci_breakdown.pairwise_ious || {}).map(([pair, score]) => (
                          <tr key={pair}>
                            <td className="py-1.5 font-mono text-slate-700">{pair}</td>
                            <td className="py-1.5 text-right font-mono text-slate-900">
                              {Number(score).toFixed(4)}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>
              </div>
            </div>
          )}
        </>
      )}
    </AppShell>
  );
}
