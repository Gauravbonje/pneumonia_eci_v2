"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, ResearchNoticeBanner, StatusBadge } from "@/components/ui";
import { apiRequest, ReviewQueueItem } from "@/lib/api";

export default function ReviewsQueuePage() {
  const { session } = useAuth();
  const [items, setItems] = useState<ReviewQueueItem[]>([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    let active = true;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const q = filter ? `&status=${encodeURIComponent(filter)}` : "";
        const res = await apiRequest<{ items: ReviewQueueItem[] }>(
          `/api/v1/reviews?limit=50&offset=0${q}`,
        );
        if (active) setItems(res.items);
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Failed to load review queue.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [session, filter]);

  return (
    <AppShell
      title="Human Research Review Queue"
      subtitle="Policy-prioritized scans awaiting independent research review and explanation quality audit."
    >
      <ResearchNoticeBanner />

      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          {error}
        </div>
      )}

      <Card
        title="Review Worklist"
        action={
          <select
            aria-label="Filter review queue"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-800"
          >
            <option value="">Policy-flagged & reviewed</option>
            <option value="PENDING_REVIEW">PENDING_REVIEW</option>
            <option value="REOPENED">REOPENED</option>
            <option value="REVIEWED">REVIEWED</option>
          </select>
        }
      >
        {loading ? (
          <p className="text-sm text-slate-500">Loading review queue...</p>
        ) : items.length === 0 ? (
          <p className="text-sm text-slate-500">No scans currently require review in this organization.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2.5 pr-4">Scan</th>
                  <th className="py-2.5 pr-4">Review State</th>
                  <th className="py-2.5 pr-4">Model Output</th>
                  <th className="py-2.5 pr-4">ECI</th>
                  <th className="py-2.5 pr-4">Corner Penalty</th>
                  <th className="py-2.5 pr-4">Policy Status</th>
                  <th className="py-2.5 text-right">Workspace</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.map((item) => (
                  <tr key={item.scan_id}>
                    <td className="py-3 pr-4 font-medium text-slate-900">{item.filename}</td>
                    <td className="py-3 pr-4">
                      <StatusBadge status={item.review_status} />
                    </td>
                    <td className="py-3 pr-4 text-slate-700">
                      {item.analysis
                        ? `${item.analysis.predicted_label} (${(item.analysis.model_probability * 100).toFixed(1)}%)`
                        : "--"}
                    </td>
                    <td className="py-3 pr-4 font-mono text-xs">
                      {item.analysis?.eci_score?.toFixed(4) ?? "--"}
                    </td>
                    <td className="py-3 pr-4 font-mono text-xs">
                      {item.analysis?.corner_penalty?.toFixed(4) ?? "--"}
                    </td>
                    <td className="py-3 pr-4">
                      {item.analysis ? <StatusBadge status={item.analysis.policy_status} /> : "--"}
                    </td>
                    <td className="py-3 text-right">
                      <Link
                        href={`/reviews/${item.scan_id}`}
                        className="rounded-md bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800"
                      >
                        Review Case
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
