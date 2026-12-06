# MC1.3.2 - Organization and Team Management UI Page

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.3-auth-ui-role-switcher

## 6-Layer Lifecycle Specification
1. **Backend API:** Consumes `GET/POST/PATCH /api/v1/users` and `GET/POST /api/v1/organizations`.
2. **Client API:** Uses `frontend/src/lib/api/admin.ts`.
3. **UI (`frontend/src/app/settings/team/page.tsx`):**
   - Tab 1: Team Members table (Name, Email, Role badge, Department, Status, Edit Role/Deactivate modal for `org_admin`/`super_admin`).
   - Tab 2 (Super Admin only): Organizations table + Create Organization modal.
   - Role guard: `employee` / `approver` see read-only Access Denied or hidden sidebar item.

## Verification Gate
- `org_admin` can invite a new `employee` in their org and see them immediately in the team table; `employee` navigating directly to `/settings/team` sees a clean 403/Restricted notice.
