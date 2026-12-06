# Registry: M1 - Multi-Tenant Auth & 5-Role RBAC

**Last verified:** 2026-12-06 / Pre-init Blueprint

## 1. Database Models (`[PLANNED]`)
- `organizations` (`backend/app/models/organization.py`): `id`, `name`, `slug`, `industry`, `default_currency`, `is_active`, `created_at`.
- `users` (`backend/app/models/user.py`): `id`, `organization_id` (FK), `email` (unique), `full_name`, `password_hash`, `role` (`super_admin|org_admin|procurement_manager|employee|approver`), `department`, `is_active`, `created_at`.

## 2. Backend Services (`[PLANNED]`)
- `backend/app/services/auth_service.py`: `authenticate_user`, `issue_tokens`, `refresh_access_token`, `get_user_profile`.
- `backend/app/services/org_user_service.py`: `list_organizations`, `create_organization`, `list_org_users`, `create_org_user`, `update_org_user_role`.

## 3. Controllers & Middleware (`[PLANNED]`)
- `backend/app/core/security.py`: Password hashing (`passlib/bcrypt`), JWT encode/decode.
- `backend/app/api/deps.py`: `get_current_user`, `get_current_tenant`, `require_roles(...)`.
- `backend/app/api/v1/auth.py`, `backend/app/api/v1/organizations.py`, `backend/app/api/v1/users.py`.

## 4. Routes (`[PLANNED]`)
- `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `GET /api/v1/auth/me`, `POST /api/v1/auth/logout`
- `GET/POST /api/v1/organizations`, `GET/PATCH /api/v1/organizations/{id}`
- `GET/POST /api/v1/users`, `PATCH /api/v1/users/{id}`

## 5. Client API & Frontend UI (`[PLANNED]`)
- `frontend/src/lib/auth-context.tsx`, `frontend/src/lib/api/auth.ts`
- Pages: `/login` (with Demo Role Switcher), `/settings/team` (Org/User management).

## 6. Cross-Module Dependencies
- Provides `current_user` & `tenant_id` context to `M2`-`M8`.
