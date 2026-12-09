"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { useAuth } from "@/components/AuthProvider";
import { Card, StatusBadge } from "@/components/ui";
import { apiRequest } from "@/lib/api";

interface OrgUserItem {
  user_id: string;
  phone_e164: string;
  full_name: string;
  role: "operator" | "reviewer" | "admin";
  is_active: boolean;
  created_at: string;
}

export default function AdminUsersPage() {
  const { session } = useAuth();
  const [users, setUsers] = useState<OrgUserItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      const res = await apiRequest<{ items: OrgUserItem[] }>("/api/v1/admin/users");
      setUsers(res.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load organization users.");
    }
  }, []);

  useEffect(() => {
    if (session) void load();
  }, [session, load]);

  async function handleRoleChange(userId: string, role: "operator" | "reviewer" | "admin") {
    setError(null);
    try {
      await apiRequest(`/api/v1/admin/users/${userId}/role`, {
        method: "PATCH",
        body: JSON.stringify({ role }),
      });
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Role update denied.");
    }
  }

  return (
    <AppShell
      title="Users & Role-Based Access Control"
      subtitle="Tenant-scoped account memberships and explicit separation of duties."
    >
      {error && (
        <div role="alert" className="rounded-md border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
          {error}
        </div>
      )}

      <Card title="Organization Members">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2.5 pr-4">Name</th>
                <th className="py-2.5 pr-4">Phone (E.164)</th>
                <th className="py-2.5 pr-4">Status</th>
                <th className="py-2.5 pr-4">Assigned Role</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.user_id}>
                  <td className="py-3 pr-4 font-medium text-slate-900">{u.full_name}</td>
                  <td className="py-3 pr-4 font-mono text-xs text-slate-600">{u.phone_e164}</td>
                  <td className="py-3 pr-4">
                    <StatusBadge status={u.is_active ? "ACTIVE" : "DISABLED"} />
                  </td>
                  <td className="py-3 pr-4">
                    <select
                      aria-label={`Role for ${u.full_name}`}
                      value={u.role}
                      disabled={u.user_id === session?.user.id}
                      onChange={(e) =>
                        void handleRoleChange(u.user_id, e.target.value as "operator" | "reviewer" | "admin")
                      }
                      className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs text-slate-800 disabled:bg-slate-100"
                    >
                      <option value="operator">operator</option>
                      <option value="reviewer">reviewer</option>
                      <option value="admin">admin</option>
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </AppShell>
  );
}
