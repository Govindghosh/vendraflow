import { apiFetch } from "@/lib/api-client";
import type { TokenPayload, UserProfile } from "@/types/auth";

export async function loginRequest(email: string, password: string) {
  return apiFetch<TokenPayload>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function refreshTokenRequest(refreshToken: string) {
  return apiFetch<TokenPayload>("/auth/refresh", {
    method: "POST",
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
}

export async function fetchMeRequest() {
  return apiFetch<UserProfile>("/auth/me");
}

export async function logoutRequest() {
  return apiFetch<{ logged_out: boolean }>("/auth/logout", {
    method: "POST",
  });
}
