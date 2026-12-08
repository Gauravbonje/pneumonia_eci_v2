import React from "react";

export function StatusBadge({ status }: { status: string }) {
  const normalized = status.toUpperCase();
  let cls = "bg-slate-100 text-slate-700 border-slate-200";
  if (
    ["COMPLETED", "REVIEWED", "NO_ADDITIONAL_FLAG", "VALID", "SUCCEEDED", "VALIDATED", "ACTIVE"].includes(
      normalized,
    )
  ) {
    cls = "bg-emerald-50 text-emerald-800 border-emerald-200";
  } else if (
    ["PROCESSING", "QUEUED", "PENDING_REVIEW", "IN_REVIEW", "REOPENED", "RETRY_WAIT"].includes(normalized)
  ) {
    cls = "bg-amber-50 text-amber-800 border-amber-200";
  } else if (
    ["FAILED", "ANALYSIS_INVALID", "REVIEW_REQUIRED", "INSUFFICIENT_EVIDENCE", "CANCELLED"].includes(
      normalized,
    )
  ) {
    cls = "bg-rose-50 text-rose-800 border-rose-200";
  }

  return (
    <span
      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium tracking-tight ${cls}`}
    >
      {status}
    </span>
  );
}

export function Card({
  title,
  subtitle,
  action,
  children,
}: {
  title?: string;
  subtitle?: string;
  action?: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white shadow-xs">
      {(title || subtitle || action) && (
        <header className="flex items-start justify-between gap-4 border-b border-slate-100 px-5 py-4">
          <div>
            {title && <h2 className="text-sm font-semibold text-slate-900">{title}</h2>}
            {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
          </div>
          {action}
        </header>
      )}
      <div className="p-5">{children}</div>
    </section>
  );
}

export function ResearchNoticeBanner() {
  return (
    <div className="rounded-md border border-amber-200 bg-amber-50/70 px-4 py-3 text-xs text-amber-900">
      <span className="font-semibold">Research Governance Notice:</span> Outputs are model-estimated
      probabilities and multi-method explanation indicators for research auditing only. This prototype is
      not clinically validated and must not be used for medical diagnosis or treatment decisions.
    </div>
  );
}
