# MC0.1.3 - Frontend Next.js Skeleton, Design Tokens, AppShell & Typed API Client

**Module:** M0-foundation-infra | **Chunk:** C0.1-repo-docker-env

## 6-Layer Lifecycle Specification
1. **DB / Backend:** Consumes `GET /api/v1/health` and all future `/api/v1/*` routes.
2. **Client API (`frontend/src/lib/api-client.ts`):**
   - Typed `apiFetch<T>(path, options)` wrapping `fetch` against `NEXT_PUBLIC_API_URL`.
   - Automatically injects `Authorization: Bearer <token>` and (if Super Admin selected a tenant) `X-Organization-Id`.
   - Parses unified `{ data, meta }` and throws typed `ApiClientError` from `{ error: { code, message, details } }`.
   - Handles `401` by clearing stored auth token and redirecting to `/login`.
3. **Types (`frontend/src/types/api.ts`):** `ApiResponse<T>`, `PaginatedResponse<T>`, `ApiErrorPayload`.
4. **UI (`frontend/src/app/layout.tsx`, `globals.css`, `components/layout/AppShell.tsx`, `components/ui/*`):**
   - Tailwind config with exact palette tokens from `docx/design.md`.
   - `AppShell` with fixed 240px Sidebar (Lucide icons, zero emojis) and 56px Topbar.
   - Reusable `StatusBadge`, `Card`, `EmptyState`, `ErrorBanner`, `TableSkeleton`.

## Verification Gate
- `npm run typecheck` (`tsc --noEmit`) and `npm run build` pass with zero errors.
