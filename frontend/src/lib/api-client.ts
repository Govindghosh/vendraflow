import type { ApiErrorPayload, ApiResponse } from "@/types/api";
import type { TokenPayload } from "@/types/auth";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

const TOKEN_STORAGE_KEY = "vendraflow_access_token";
const REFRESH_TOKEN_STORAGE_KEY = "vendraflow_refresh_token";
const ORG_OVERRIDE_KEY = "vendraflow_super_admin_org_id";

export const AUTH_REFRESHED_EVENT = "vendraflow:auth-refreshed";
export const AUTH_CLEARED_EVENT = "vendraflow:auth-cleared";

let refreshInFlight: Promise<TokenPayload | null> | null = null;

export class ApiClientError extends Error {
  code: string;
  status: number;
  details: unknown[];

  constructor(code: string, message: string, status: number, details: unknown[] = []) {
    super(message);
    this.name = "ApiClientError";
    this.code = code;
    this.status = status;
    this.details = details;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export function getStoredRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(REFRESH_TOKEN_STORAGE_KEY);
}

export function setStoredRefreshToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(REFRESH_TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(REFRESH_TOKEN_STORAGE_KEY);
  }
}

export function getStoredOrgOverride(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(ORG_OVERRIDE_KEY);
}

export function setStoredOrgOverride(orgId: string | null): void {
  if (typeof window === "undefined") return;
  if (orgId) {
    window.localStorage.setItem(ORG_OVERRIDE_KEY, orgId);
  } else {
    window.localStorage.removeItem(ORG_OVERRIDE_KEY);
  }
}

export function clearAuthStorage(): void {
  setStoredToken(null);
  setStoredRefreshToken(null);
  setStoredOrgOverride(null);
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(AUTH_CLEARED_EVENT));
  }
}

export function decodeTokenExpiryMs(token: string): number | null {
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return null;
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64.padEnd(base64.length + ((4 - (base64.length % 4)) % 4), "=");
    const payload = JSON.parse(atob(padded)) as { exp?: unknown };
    return typeof payload.exp === "number" ? payload.exp * 1000 : null;
  } catch {
    return null;
  }
}

export function isTokenExpiringSoon(token: string | null, bufferMs = 15_000): boolean {
  if (!token) return true;
  const expMs = decodeTokenExpiryMs(token);
  if (expMs === null) return false;
  return Date.now() + bufferMs >= expMs;
}

export async function refreshSessionSingleFlight(): Promise<TokenPayload | null> {
  if (typeof window === "undefined") return null;
  const refreshToken = getStoredRefreshToken();
  if (!refreshToken) return null;

  if (!refreshInFlight) {
    refreshInFlight = (async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/auth/refresh`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (!res.ok) {
          clearAuthStorage();
          return null;
        }
        const json = (await res.json()) as ApiResponse<TokenPayload>;
        setStoredToken(json.data.access_token);
        setStoredRefreshToken(json.data.refresh_token);
        if (json.data.user.role !== "super_admin") {
          setStoredOrgOverride(null);
        }
        window.dispatchEvent(
          new CustomEvent<TokenPayload>(AUTH_REFRESHED_EVENT, { detail: json.data })
        );
        return json.data;
      } catch {
        return null;
      } finally {
        refreshInFlight = null;
      }
    })();
  }

  return refreshInFlight;
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  _isRetry = false
): Promise<ApiResponse<T>> {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const isAuthLifecycleEndpoint =
    normalizedPath.startsWith("/auth/login") ||
    normalizedPath.startsWith("/auth/refresh") ||
    normalizedPath.startsWith("/auth/logout");

  let token = getStoredToken();
  if (
    typeof window !== "undefined" &&
    !isAuthLifecycleEndpoint &&
    !_isRetry &&
    getStoredRefreshToken() &&
    isTokenExpiringSoon(token, 15_000)
  ) {
    const refreshed = await refreshSessionSingleFlight();
    if (refreshed) {
      token = refreshed.access_token;
    }
  }

  const headers = new Headers(options.headers ?? {});
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const orgOverride = getStoredOrgOverride();
  if (orgOverride && !headers.has("X-Organization-Id")) {
    headers.set("X-Organization-Id", orgOverride);
  }
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${normalizedPath}`, {
    ...options,
    headers,
  });

  if (
    response.status === 401 &&
    !_isRetry &&
    !isAuthLifecycleEndpoint &&
    typeof window !== "undefined" &&
    getStoredRefreshToken()
  ) {
    const refreshed = await refreshSessionSingleFlight();
    if (refreshed) {
      const retryHeaders = new Headers(options.headers ?? {});
      retryHeaders.set("Authorization", `Bearer ${refreshed.access_token}`);
      return apiFetch<T>(normalizedPath, { ...options, headers: retryHeaders }, true);
    }
  }

  if (!response.ok) {
    let payload: ApiErrorPayload | null = null;
    try {
      payload = (await response.json()) as ApiErrorPayload;
    } catch {
      payload = null;
    }
    if (
      response.status === 401 &&
      !normalizedPath.startsWith("/auth/login") &&
      typeof window !== "undefined"
    ) {
      clearAuthStorage();
      if (!window.location.pathname.startsWith("/login")) {
        window.location.href = "/login";
      }
    }
    throw new ApiClientError(
      payload?.error?.code ?? "HTTP_ERROR",
      payload?.error?.message ?? `Request failed with status ${response.status}`,
      response.status,
      payload?.error?.details ?? []
    );
  }

  return (await response.json()) as ApiResponse<T>;
}
