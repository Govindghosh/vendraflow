# MC1.2.1 - API-Level RBAC Dependency & Tenant Context Guard

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.2-rbac-middleware-admin-crud

## 6-Layer Lifecycle Specification
1. **Middleware / Dependencies (`backend/app/api/deps.py`):**
   - `get_current_user(token)` decodes JWT, loads active `User` from DB, rejects disabled users (`401`).
   - `get_current_tenant(current_user, x_organization_id: Optional[UUID] = Header(None))`:
     - If `current_user.role == UserRole.SUPER_ADMIN`: uses `x_organization_id` if provided, else `None` (global scope allowed only on cross-org admin/dashboard read endpoints; write endpoints require explicit org).
     - For ALL other 4 roles: strictly ignores `x_organization_id` (or raises `403 TENANT_ISOLATION_VIOLATION` if mismatched header is sent) and returns `current_user.organization_id`.
   - `require_roles(*allowed_roles: UserRole)` FastAPI dependency returning `403 FORBIDDEN` when `current_user.role not in allowed_roles`.
2. **Cross-Module Connections:** Every router in `M2`-`M7` uses `Depends(require_roles(...))` and `Depends(get_current_tenant)`.

## Verification Gate
- Unit/API tests prove non-Super-Admin passing `X-Organization-Id` of another org gets `403`, and unauthorized role gets `403`.
