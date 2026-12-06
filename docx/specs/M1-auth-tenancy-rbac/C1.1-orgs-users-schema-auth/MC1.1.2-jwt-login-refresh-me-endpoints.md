# MC1.1.2 - JWT Auth Service, Controller & Endpoints

**Module:** M1-auth-tenancy-rbac | **Chunk:** C1.1-orgs-users-schema-auth

## 6-Layer Lifecycle Specification
1. **DB:** Reads `users` and `organizations`.
2. **Service (`backend/app/services/auth_service.py`):**
   - `authenticate(email, password)` verifies active user + active org + password hash.
   - `create_access_token(user)` & `create_refresh_token(user)` embedding `sub` (user_id), `organization_id`, `role`, `exp`, `type`.
3. **Controller & DTOs (`backend/app/schemas/auth.py`, `backend/app/api/v1/auth.py`):**
   - `LoginRequest(email, password)`, `TokenResponse(access_token, refresh_token, token_type, user: UserProfileDTO)`.
4. **Routes:**
   - `POST /api/v1/auth/login`
   - `POST /api/v1/auth/refresh`
   - `GET /api/v1/auth/me`
   - `POST /api/v1/auth/logout`
5. **Client API (`frontend/src/lib/api/auth.ts`, `frontend/src/lib/auth-context.tsx`):**
   - `login()`, `refresh()`, `fetchMe()`, `logout()`, persistent session storage + token state.
6. **UI:** Consumed by `/login` and `AppShell` Topbar.

## Verification Gate
- Integration test confirms valid login returns JWT containing `organization_id` and `role`, invalid password returns `401`, `/me` returns current user profile.
