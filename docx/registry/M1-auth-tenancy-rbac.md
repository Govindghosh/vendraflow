# Registry: M1 - Multi-Tenant Auth & 5-Role RBAC

**Last verified:** 2026-12-06 / M1 verified (`pytest` 10/10, `ruff` 0 errors, `next build` pass)

## 1. Database Models (`[VERIFIED]`)
- `Organization` (`organizations`) in [organization.py](file:///D:/DC-STUDIO/vendraflow/backend/app/models/organization.py): `id`, `name`, `slug`, `industry`, `default_currency`, `is_active`, `created_at`, `updated_at`.
- `User` (`users`) & `UserRole` in [user.py](file:///D:/DC-STUDIO/vendraflow/backend/app/models/user.py): `id`, `organization_id`, `email`, `full_name`, `password_hash`, `role`, `department`, `is_active`, `created_at`, `updated_at`.
- Migration: [0002_m1_orgs_users.py](file:///D:/DC-STUDIO/vendraflow/backend/alembic/versions/0002_m1_orgs_users.py).

## 2. Backend Services & Security (`[VERIFIED]`)
- [security.py](file:///D:/DC-STUDIO/vendraflow/backend/app/core/security.py): `hash_password`, `verify_password` (bcrypt), `create_access_token`, `create_refresh_token`, `decode_token`.
- [deps.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/deps.py): `get_current_user`, `get_current_tenant`, `get_required_tenant`, `require_roles`.
- [auth_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/auth_service.py): `authenticate_user`, `refresh_user_tokens`, `build_user_profile`.
- [org_user_service.py](file:///D:/DC-STUDIO/vendraflow/backend/app/services/org_user_service.py): `list_organizations`, `create_organization`, `update_organization`, `list_users`, `create_user`, `update_user`.
- [demo_users.py](file:///D:/DC-STUDIO/vendraflow/backend/app/seeds/demo_users.py): `seed_demo_orgs_and_users` (3 orgs, 21 users across all 5 roles).

## 3. Controllers & Routes (`[VERIFIED]`)
- [auth.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/auth.py): `POST /api/v1/auth/login`, `POST /api/v1/auth/refresh`, `GET /api/v1/auth/me`, `POST /api/v1/auth/logout`.
- [organizations.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/organizations.py): `GET /api/v1/organizations`, `POST /api/v1/organizations`, `PATCH /api/v1/organizations/{org_id}`.
- [users.py](file:///D:/DC-STUDIO/vendraflow/backend/app/api/v1/users.py): `GET /api/v1/users`, `POST /api/v1/users`, `PATCH /api/v1/users/{user_id}`.

## 4. Client API & Frontend UI (`[VERIFIED]`)
- [auth-context.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/auth-context.tsx), [api/auth.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/auth.ts), [api/admin.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/lib/api/admin.ts), [types/auth.ts](file:///D:/DC-STUDIO/vendraflow/frontend/src/types/auth.ts).
- [AuthenticatedShell.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/components/layout/AuthenticatedShell.tsx): User badge, Super Admin org scope selector, role switcher link, logout.
- Pages: [login/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/login/page.tsx) (Demo Role Switcher), [settings/team/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/settings/team/page.tsx), [dashboard/page.tsx](file:///D:/DC-STUDIO/vendraflow/frontend/src/app/dashboard/page.tsx).
