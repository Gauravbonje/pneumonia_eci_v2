"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "@/components/AppShell";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest, ScanListItem } from "@/lib/api";

export default function ScansListPage() {
  const [items, setItems] = useState<ScanListItem[]>([]);
  const [total, setTotal] = useState(0);
  const [reviewFilter, setReviewFilter] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      const q = reviewFilter ? `&review_status=${encodeURIComponent(reviewFilter)}` : "";
      const res = await apiRequest<{ total: number; items: ScanListItem[] }>(
        `/api/v1/scans?limit=50&offset=0${q}`,
      );
      if (active) {
        setItems(res.items);
        setTotal(res.total);
        setLoading(false);
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [reviewFilter]);

  return (
    <AppShell
      title="Radiograph Scans"
      subtitle="Organization-scoped chest radiograph submissions, ECI scores, and governance review status."
    >
      <Card
        title={`Uploaded Scans (${total})`}
        action={
          <div className="flex items-center gap-3">
            <select
              aria-label="Filter by review status"
              value={reviewFilter}
              onChange={(e) => setReviewFilter(e.target.value)}
              className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-800"
            >
              <option value="">All review states</option>
              <option value="PENDING_REVIEW">PENDING_REVIEW</option>
              <option value="REVIEWED">REVIEWED</option>
              <option value="REOPENED">REOPENED</option>
              <option value="NOT_REQUESTED">NOT_REQUESTED</option>
            </select>
            <Link
              href="/scans/new"
              className="rounded-md bg-slate-900 px-3 py-1.5 text-xs font-medium text-white hover:bg-slate-800"
            >
              Upload Scan
            </Link>
          </div>
        }
      >
        {loading ? (
          <p className="text-sm text-slate-500">Loading scans...</p>
        ) : items.length === 0 ? (
          <p className="text-sm text-slate-500">No scans match the selected filter.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2.5 pr-4">File</th>
                  <th className="py-2.5 pr-4">Job Status</th>
                  <th className="py-2.5 pr-4">Prediction</th>
                  <th className="py-2.5 pr-4">ECI Score</th>
                  <th className="py-2.5 pr-4">Policy Status</th>
                  <th className="py-2.5 pr-4">Review State</th>
                  <th className="py-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/70">
                    <td className="py-3 pr-4 font-medium text-slate-900">{item.filename}</td>
                    <td className="py-3 pr-4">
                      <StatusBadge status={item.latest_job?.status || "UNKNOWN"} />
                    </td>
                    <td className="py-3 pr-4 text-slate-700">
                      {item.latest_analysis
                        ? `${item.latest_analysis.predicted_label} (${(item.latest_analysis.model_probability * 100).toFixed(1)}%)`
                        : "--"}
                    </td>
                    <td className="py-3 pr-4 font-mono text-xs text-slate-700">
                      {item.latest_analysis?.eci_score !== null && item.latest_analysis?.eci_score !== undefined
                        ? item.latest_analysis.eci_score.toFixed(4)
                        : "--"}
                    </td>
                    <td className="py-3 pr-4">
                      {item.latest_analysis ? <StatusBadge status={item.latest_analysis.policy_status} /> : "--"}
                    </td>
                    <td className="py-3 pr-4">
                      <StatusBadge status={item.review_status} />
                    </td>
                    <td className="py-3 text-right">
                      <Link
                        href={`/scans/${item.id}`}
                        className="text-xs font-medium text-slate-900 hover:underline"
                      >
                        Inspect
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
