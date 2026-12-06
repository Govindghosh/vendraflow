# MC1.2.2 - Organization and User Management API

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.2-rbac-middleware-admin-crud

## 6-Layer Lifecycle Specification
1. **DB:** `organizations`, `users`.
2. **Service (`backend/app/services/org_user_service.py`):**
   - Org CRUD (`super_admin` creates/updates any org; others read own org only).
   - User CRUD (`super_admin` manages across orgs; `org_admin` manages users strictly inside own `organization_id` and cannot assign `super_admin` role).
3. **Controller & Routes (`backend/app/api/v1/organizations.py`, `users.py`):**
   - `GET /api/v1/organizations`, `POST /api/v1/organizations` (`super_admin`), `PATCH /api/v1/organizations/{id}` (`super_admin`)
   - `GET /api/v1/users` (`super_admin`, `org_admin`, `procurement_manager`), `POST /api/v1/users` (`super_admin`, `org_admin`), `PATCH /api/v1/users/{id}` (`super_admin`, `org_admin`)
4. **Client API (`frontend/src/lib/api/admin.ts`):** `listOrganizations`, `listUsers`, `createUser`, `updateUser`.
5. **UI:** Wired to `/settings/team` (`MC1.3.2`) and Super Admin org selector in Topbar.

## Verification Gate
- Test verifies `org_admin` of Org A cannot list or create users in Org B, and cannot elevate self/others to `super_admin`.
