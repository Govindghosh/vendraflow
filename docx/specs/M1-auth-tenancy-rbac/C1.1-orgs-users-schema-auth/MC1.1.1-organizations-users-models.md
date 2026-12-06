# MC1.1.1 - Organizations and Users Models & 5-Role Enum

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.1-orgs-users-schema-auth

## 6-Layer Lifecycle Specification
1. **DB (`backend/app/models/organization.py`, `backend/app/models/user.py` + Alembic migration):**
   - `organizations`: `id` (UUID PK), `name` (str, unique), `slug` (str, unique), `industry` (str), `default_currency` (str, default `"USD"`), `is_active` (bool), `created_at`, `updated_at`.
   - `UserRole` enum: `super_admin`, `org_admin`, `procurement_manager`, `employee`, `approver`.
   - `users`: `id` (UUID PK), `organization_id` (FK -> `organizations.id`), `email` (unique, indexed), `full_name` (str), `password_hash` (str), `role` (Enum `UserRole`), `department` (str), `is_active` (bool), `created_at`, `updated_at`.
2. **Service (`backend/app/core/security.py`):** `hash_password`, `verify_password` (`bcrypt`).

## Verification Gate
- Migration creates `organizations` and `users` tables cleanly; password hashing/verification unit test passes.
