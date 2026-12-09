"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { z } from "zod";
import { ShieldCheck } from "lucide-react";
import { apiRequest, ApiClientError, AuthSessionResponse, setCsrfToken } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";

const loginSchema = z.object({
  phone: z.string().min(7, "Enter a valid phone number (e.g. +919000000101).").max(32),
  password: z.string().min(1, "Password is required."),
  organizationSlug: z.string().optional(),
});

export default function LoginPage() {
  const router = useRouter();
  const { refreshSession } = useAuth();
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [organizationSlug, setOrganizationSlug] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    const parsed = loginSchema.safeParse({ phone, password, organizationSlug });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message || "Invalid login input.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await apiRequest<AuthSessionResponse>("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({
          phone: parsed.data.phone,
          password: parsed.data.password,
          organization_slug: parsed.data.organizationSlug?.trim() || null,
        }),
      });
      setCsrfToken(res.csrf_token);
      await refreshSession();
      if (res.role === "reviewer") {
        router.replace("/reviews");
      } else if (res.role === "admin") {
        router.replace("/admin/system");
      } else {
        router.replace("/dashboard");
      }
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to reach authentication service.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-12">
      <div className="w-full max-w-md rounded-lg border border-slate-200 bg-white p-8 shadow-xs">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-slate-900 text-white">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight text-slate-900">ECI TrustOps</h1>
            <p className="text-xs text-slate-500">Explainable AI Governance Platform</p>
          </div>
        </div>

        <p className="mt-4 text-xs leading-relaxed text-slate-600">
          Sign in with your organization phone number and password. Access permissions and scan
          visibility are scoped strictly to your assigned tenant and role.
        </p>

        {error && (
          <div
            role="alert"
            className="mt-4 rounded-md border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-800"
          >
            {error}
          </div>
        )}

        <form onSubmit={(e) => void handleSubmit(e)} className="mt-5 space-y-4">
          <div>
            <label htmlFor="phone" className="block text-xs font-medium text-slate-700">
              Phone Number
            </label>
            <input
              id="phone"
              name="phone"
              type="tel"
              autoComplete="tel"
              placeholder="+919000000101"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
              className="mt-1.5 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-slate-900"
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-xs font-medium text-slate-700">
              Password
            </label>
            <input
              id="password"
              name="password"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="mt-1.5 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-slate-900"
            />
          </div>

          <div>
            <label htmlFor="orgSlug" className="block text-xs font-medium text-slate-700">
              Organization Slug <span className="text-slate-400">(optional)</span>
            </label>
            <input
              id="orgSlug"
              name="orgSlug"
              type="text"
              placeholder="org-alpha"
              value={organizationSlug}
              onChange={(e) => setOrganizationSlug(e.target.value)}
              className="mt-1.5 block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-slate-900"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-md bg-slate-900 px-4 py-2.5 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-60"
          >
            {submitting ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <div className="mt-6 rounded-md border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-[11px] text-slate-600">
          Research & educational prototype (CSET400C Group G375). Not a clinically certified medical
          device.
        </div>
      </div>
    </div>
  );
}
