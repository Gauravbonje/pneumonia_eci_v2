"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  ClipboardCheck,
  FileSearch,
  Layers,
  LayoutDashboard,
  LogOut,
  Settings,
  ShieldAlert,
  Upload,
  Users,
} from "lucide-react";
import { useAuth } from "@/components/AuthProvider";

interface NavItem {
  href: string;
  label: string;
  roles: Array<"operator" | "reviewer" | "admin">;
  icon: React.ComponentType<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Overview", roles: ["operator", "reviewer", "admin"], icon: LayoutDashboard },
  { href: "/scans/new", label: "Upload Scan", roles: ["operator", "reviewer", "admin"], icon: Upload },
  { href: "/scans", label: "Scans", roles: ["operator", "reviewer", "admin"], icon: FileSearch },
  { href: "/jobs", label: "Processing Jobs", roles: ["operator", "reviewer", "admin"], icon: Activity },
  { href: "/reviews", label: "Review Queue", roles: ["reviewer", "admin"], icon: ClipboardCheck },
  { href: "/models", label: "Model Registry", roles: ["operator", "reviewer", "admin"], icon: Layers },
  { href: "/admin/system", label: "System Observability", roles: ["admin"], icon: Activity },
  { href: "/admin/audit", label: "Audit Trail", roles: ["admin"], icon: ShieldAlert },
  { href: "/admin/users", label: "Users & Roles", roles: ["admin"], icon: Users },
  { href: "/settings", label: "Settings", roles: ["operator", "reviewer", "admin"], icon: Settings },
];

export function AppShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  const { session, loading, logout } = useAuth();
  const pathname = usePathname();

  if (loading || !session) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-500">
        Verifying authenticated workspace session...
      </div>
    );
  }

  const allowedNav = NAV_ITEMS.filter((item) => item.roles.includes(session.role));

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="flex w-64 shrink-0 flex-col border-r border-slate-200 bg-white">
        <div className="border-b border-slate-200 px-5 py-4">
          <div className="text-sm font-bold tracking-tight text-slate-900">ECI TrustOps</div>
          <div className="mt-0.5 text-xs text-slate-500">AI Governance Platform</div>
        </div>

        <nav aria-label="Primary" className="flex-1 space-y-0.5 px-3 py-4">
          {allowedNav.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || (item.href !== "/scans" && pathname.startsWith(`${item.href}/`));
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? "bg-slate-900 text-white"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 p-4 text-xs">
          <div className="font-semibold text-slate-900">{session.user.full_name}</div>
          <div className="mt-0.5 text-slate-500">{session.organization.name}</div>
          <div className="mt-2 flex items-center justify-between">
            <span className="rounded bg-slate-100 px-2 py-0.5 font-mono text-[11px] uppercase text-slate-700">
              {session.role}
            </span>
            <button
              type="button"
              onClick={() => void logout()}
              className="inline-flex items-center gap-1 text-slate-600 hover:text-rose-700"
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </button>
          </div>
        </div>
      </aside>

      <main className="flex-1 overflow-x-hidden">
        <header className="border-b border-slate-200 bg-white px-8 py-5">
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">{title}</h1>
          {subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}
        </header>
        <div className="mx-auto max-w-7xl space-y-6 px-8 py-6">{children}</div>
      </main>
    </div>
  );
}
