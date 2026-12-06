# MC1.3.1 - Login Page, Auth Route Guard & Demo Role Switcher

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.3-auth-ui-role-switcher

## 6-Layer Lifecycle Specification
1. **Client API / State (`frontend/src/lib/auth-context.tsx`):**
   - Stores JWT & current user profile; supports `switchDemoAccount(email, password)` for seeded demo evaluation.
   - Exposes `selectedOrgId` state for `super_admin` only.
2. **UI Pages & Components:**
   - `/login` (`frontend/src/app/login/page.tsx`): Clean enterprise login form + "Quick Demo Accounts" cards grouped by Organization (`Apex Manufacturing`, `Nova Industrial`, `Global Super Admin`) covering all 5 roles so reviewers can test RBAC & multi-tenancy in 1 click.
   - `Topbar` Role Switcher modal/dropdown + current org/role badge.
   - Route guard redirecting unauthenticated requests to `/login`.

## Verification Gate
- Logging in via form or Demo Role Switcher lands on `/dashboard` with correct Topbar role badge and org context.
