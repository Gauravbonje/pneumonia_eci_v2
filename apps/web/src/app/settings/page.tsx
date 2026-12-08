"use client";

import React from "react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card } from "@/components/ui";

export default function SettingsPage() {
  const { session, logout } = useAuth();

  return (
    <AppShell
      title="Session & Platform Governance"
      subtitle="Active session identity, organization isolation boundary, and role separation."
    >
      <Card title="Current Authenticated Session">
        {session && (
          <dl className="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-xs text-slate-500">User</dt>
              <dd className="font-medium text-slate-900">{session.user.full_name}</dd>
            </div>
            <div>
              <dt className="text-xs text-slate-500">Phone (Normalized E.164)</dt>
              <dd className="font-mono text-slate-900">{session.user.phone_e164}</dd>
            </div>
            <div>
              <dt className="text-xs text-slate-500">Organization Tenant</dt>
              <dd className="font-medium text-slate-900">
                {session.organization.name} ({session.organization.slug})
              </dd>
            </div>
            <div>
              <dt className="text-xs text-slate-500">Active Role</dt>
              <dd className="font-mono uppercase text-slate-900">{session.role}</dd>
            </div>
          </dl>
        )}
        <div className="mt-6">
          <button
            type="button"
            onClick={() => void logout()}
            className="rounded-md border border-rose-300 px-4 py-2 text-xs font-medium text-rose-800 hover:bg-rose-50"
          >
            Revoke Session & Sign Out
          </button>
        </div>
      </Card>
    </AppShell>
  );
}
