import { apiFetch } from "@/lib/api-client";
import { AUTH_ENDPOINTS } from "@/lib/constants";
import type { TokenPayload, UserProfile } from "@/types/auth";

export async function loginRequest(email: string, password: string) {
  return apiFetch<TokenPayload>(AUTH_ENDPOINTS.LOGIN, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function refreshTokenRequest(refreshToken: string) {
  return apiFetch<TokenPayload>(AUTH_ENDPOINTS.REFRESH, {
    method: "POST",
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export async function fetchMeRequest() {
  return apiFetch<UserProfile>(AUTH_ENDPOINTS.ME);
}

export async function logoutRequest() {
  return apiFetch<{ logged_out: boolean }>(AUTH_ENDPOINTS.LOGOUT, {
    method: "POST",
  });
}
