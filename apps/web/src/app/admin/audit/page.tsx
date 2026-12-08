"use client";

import React, { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest } from "@/lib/api";

interface AuditItem {
  id: number;
  action: string;
  resource_type: string;
  resource_id: string | null;
  outcome: string;
  correlation_id: string | null;
  details: Record<string, unknown>;
  created_at: string;
}

export default function AdminAuditPage() {
  const { session } = useAuth();
  const [events, setEvents] = useState<AuditItem[]>([]);
  const [total, setTotal] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!session) return;
    let active = true;
    async function load() {
      try {
        const res = await apiRequest<{ total: number; items: AuditItem[] }>(
          "/api/v1/admin/audit?limit=100&offset=0",
        );
        if (active) {
          setEvents(res.items);
          setTotal(res.total);
        }
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Failed to load audit events.");
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [session]);

  return (
    <AppShell
      title="Organization Audit Trail"
      subtitle="Application-level append-only audit log recording logins, uploads, reviews, denials, and model activations."
    >
      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}

      <Card title={`Audit Events (${total})`}>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 uppercase text-slate-500">
                <th className="py-2 pr-3">Timestamp</th>
                <th className="py-2 pr-3">Action</th>
                <th className="py-2 pr-3">Resource</th>
                <th className="py-2 pr-3">Outcome</th>
                <th className="py-2 pr-3">Correlation ID</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((ev) => (
                <tr key={ev.id}>
                  <td className="py-2.5 pr-3 text-slate-600">{new Date(ev.created_at).toLocaleString()}</td>
                  <td className="py-2.5 pr-3 font-mono font-medium text-slate-900">{ev.action}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-700">
                    {ev.resource_type}:{ev.resource_id?.slice(0, 8) || "-"}
                  </td>
                  <td className="py-2.5 pr-3">
                    <StatusBadge status={ev.outcome} />
                  </td>
                  <td className="py-2.5 pr-3 font-mono text-slate-500">{ev.correlation_id?.slice(0, 12) || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </AppShell>
  );
}
