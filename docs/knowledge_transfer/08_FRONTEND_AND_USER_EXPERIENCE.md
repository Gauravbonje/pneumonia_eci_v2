# 08 — Frontend Architecture & User Experience

Built with **Next.js 15.5 (`App Router`) + React 19 + TypeScript (strict) + Tailwind CSS v4 + Zod + Lucide Icons**. Legacy Streamlit app (`demo_app/app.py`) is kept isolated as a standalone research demo.

## 1. Core Frontend Mechanics
- **Typed API Client (`apps/web/src/lib/api.ts`):** Uses `credentials: "include"` for `HttpOnly` cookie sessions (`eci_session`). Stores `csrf_token` strictly in module-scoped memory (`cachedCsrfToken`) — zero `localStorage` tokens, zero `NEXT_PUBLIC_*` secrets. Automatically attaches `X-CSRF-Token` on `POST|PUT|PATCH|DELETE`.
- **Auth Context (`apps/web/src/components/AuthProvider.tsx`):** Fetches `GET /api/v1/auth/me` on mount, hydrates `csrf_token`, redirects unauthenticated users away from protected routes to `/login`.
- **Shell & Role Navigation (`apps/web/src/components/AppShell.tsx`):** Filters sidebar links strictly by `session.role` (`operator`, `reviewer`, `admin`); provides sign-out button calling `POST /api/v1/auth/logout`.
- **Design System (`apps/web/src/components/ui.tsx`):** Neutral slate enterprise theme, semantic `StatusBadge`, `Card`, `ResearchNoticeBanner`, zero emojis, zero Google Font network fetches (uses system UI font stack).

## 2. Complete Page Inventory (`13` Application Routes)

| Route | Allowed Roles | Backend Calls | Implemented UI Behavior & Functional Status | Source File |
|---|---|---|---|---|
| `/` | Public | `/api/v1/auth/me` | Redirects to `/dashboard` or `/login`. | `apps/web/src/app/page.tsx` |
| `/login` | Public | `POST /auth/login`, `GET /auth/me` | Zod phone/password validation, optional org slug, role-based post-login redirect (`/reviews` for reviewer, `/admin/system` for admin, `/dashboard` for operator). **VERIFIED** | `apps/web/src/app/login/page.tsx` |
| `/dashboard` | All auth | `GET /scans`, `GET /jobs` | Live tenant scan counts, active/failed job counters, flagged count, recent scans & jobs tables with empty states. **VERIFIED** | `apps/web/src/app/dashboard/page.tsx` |
| `/scans` | All auth | `GET /scans` | Paginated scans list with `review_status` filter dropdown and links to `/scans/[id]`. **VERIFIED** | `apps/web/src/app/scans/page.tsx` |
| `/scans/new` | All auth | `POST /scans`, `GET /jobs/{id}`, `EventSource /jobs/{id}/events` | File picker, Fast vs Full XAI mode checkbox, UUID `Idempotency-Key`, live SSE stage progress bar & event log (`Last-Event-ID` / terminal `STREAM_END`). **VERIFIED** | `apps/web/src/app/scans/new/page.tsx` |
| `/scans/[id]` | All auth | `GET /scans/{id}`, `GET /scans/{id}/analysis`, `GET /artifacts/{id}` | Prediction card, ECI v2 card, Corner Penalty + `lung_mask_source`, side-by-side original radiograph vs overlay with interactive opacity slider (`15–100%`) and 5 artifact selector tabs (`lung_mask`, `gradcam`, `ig`, `shap`, `lime`), deterministic policy rules, LLM/fallback evidence summary, provenance & pairwise IoU table. **VERIFIED** | `apps/web/src/app/scans/[id]/page.tsx` |
| `/jobs` | All auth | `GET /jobs`, `POST /jobs/{id}/retry`, `POST /jobs/{id}/cancel` | Auto-polls every 4s, shows stage progress & cache hit indicator, functional Retry (on `FAILED`) and Cancel (on `QUEUED`/`RETRY_WAIT`). **VERIFIED** | `apps/web/src/app/jobs/page.tsx` |
| `/reviews` | `reviewer`, `admin` | `GET /reviews` | Policy-prioritized queue with `review_status` filter. **VERIFIED** | `apps/web/src/app/reviews/page.tsx` |
| `/reviews/[id]` | `reviewer`, `admin` (`reviewer` submits) | `GET /scans/{id}`, `GET /analysis`, `GET /reviews/{id}`, `POST /scans/{id}/reviews` | Displays all valid artifacts, policy text, optimistic-lock `expected_version` form (disabled with explanation for non-reviewers), and persisted review history. **VERIFIED** | `apps/web/src/app/reviews/[id]/page.tsx` |
| `/models` | All auth (`admin` activates) | `GET /models`, `POST /models/{id}/activate` | Lists checkpoints, SHA-256 hashes, `N=60` eval metrics, policy threshold specs; Admin sees `Verify & Activate` confirmation button. **VERIFIED** | `apps/web/src/app/models/page.tsx` |
| `/admin/users` | `admin` | `GET /admin/users`, `PATCH /admin/users/{id}/role` | Org user list + live role dropdown (self-demotion disabled). **VERIFIED** | `apps/web/src/app/admin/users/page.tsx` |
| `/admin/audit` | `admin` | `GET /admin/audit` | Append-only audit events table with timestamps, action, resource, outcome, correlation ID. **VERIFIED** | `apps/web/src/app/admin/audit/page.tsx` |
| `/admin/system` | `admin` | `GET /admin/metrics` | Auto-polls 5s: Worker heartbeat badge, Redis status, queue depth, outbox pending, cache hit rate, measured p50/p95 runtime, job status distribution, LLM fallback stats. **VERIFIED** | `apps/web/src/app/admin/system/page.tsx` |
| `/settings` | All auth | `AuthProvider` | Session identity, normalized phone, org tenant, role, revoke logout button. **IMPLEMENTED** | `apps/web/src/app/settings/page.tsx` |

## 3. UI Caveats & Limitations
- Note that `apps/web/package.json` implements native `fetch` + `React` hooks + `EventSource` directly (TanStack Query was intentionally omitted to reduce bundle bloat and stay strictly within SSD constraints).
- `/scans/new` uploads one file per submission (`Idempotency-Key` generated client-side); multi-file drag-and-drop queue batching is not implemented.
- Client route hiding in `AppShell` is convenience UX only; real security is enforced server-side (`403`/`404`).
