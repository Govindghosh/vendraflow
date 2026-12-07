import {
  APP_ROUTES,
  AUTH_ENDPOINTS,
  AUTH_EVENTS,
  HTTP_HEADERS,
  STORAGE_KEYS,
} from "@/lib/constants";
import { FRONTEND_ENV } from "@/lib/env";
import type { ApiErrorPayload, ApiResponse } from "@/types/api";
import type { TokenPayload } from "@/types/auth";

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
  return window.localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, token);
  } else {
    window.localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
  }
}

export function getStoredRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
}

export function setStoredRefreshToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, token);
  } else {
    window.localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
  }
}

export function getStoredOrgOverride(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(STORAGE_KEYS.SUPER_ADMIN_ORG_ID);
}

export function setStoredOrgOverride(orgId: string | null): void {
  if (typeof window === "undefined") return;
  if (orgId) {
    window.localStorage.setItem(STORAGE_KEYS.SUPER_ADMIN_ORG_ID, orgId);
  } else {
    window.localStorage.removeItem(STORAGE_KEYS.SUPER_ADMIN_ORG_ID);
  }
}

export function clearAuthStorage(): void {
  setStoredToken(null);
  setStoredRefreshToken(null);
  setStoredOrgOverride(null);
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(AUTH_EVENTS.CLEARED));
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

export function isTokenExpiringSoon(
  token: string | null,
  bufferMs = FRONTEND_ENV.TOKEN_EXPIRE_SKEW_MS
): boolean {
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
        const res = await fetch(`${FRONTEND_ENV.API_BASE_URL}${AUTH_ENDPOINTS.REFRESH}`, {
          method: "POST",
          headers: { [HTTP_HEADERS.CONTENT_TYPE]: HTTP_HEADERS.JSON_MIME },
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
          new CustomEvent<TokenPayload>(AUTH_EVENTS.REFRESHED, { detail: json.data })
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
    normalizedPath.startsWith(AUTH_ENDPOINTS.LOGIN) ||
    normalizedPath.startsWith(AUTH_ENDPOINTS.REFRESH) ||
    normalizedPath.startsWith(AUTH_ENDPOINTS.LOGOUT);

  let token = getStoredToken();
  if (
    typeof window !== "undefined" &&
    !isAuthLifecycleEndpoint &&
    !_isRetry &&
    getStoredRefreshToken() &&
    isTokenExpiringSoon(token, FRONTEND_ENV.TOKEN_EXPIRE_SKEW_MS)
  ) {
    const refreshed = await refreshSessionSingleFlight();
    if (refreshed) {
      token = refreshed.access_token;
    }
  }

  const headers = new Headers(options.headers ?? {});
  if (token && !headers.has(HTTP_HEADERS.AUTHORIZATION)) {
    headers.set(HTTP_HEADERS.AUTHORIZATION, `${HTTP_HEADERS.BEARER_PREFIX}${token}`);
  }
  const orgOverride = getStoredOrgOverride();
  if (orgOverride && !headers.has(HTTP_HEADERS.ORG_ID)) {
    headers.set(HTTP_HEADERS.ORG_ID, orgOverride);
  }
  if (!(options.body instanceof FormData) && !headers.has(HTTP_HEADERS.CONTENT_TYPE)) {
    headers.set(HTTP_HEADERS.CONTENT_TYPE, HTTP_HEADERS.JSON_MIME);
  }

  const response = await fetch(`${FRONTEND_ENV.API_BASE_URL}${normalizedPath}`, {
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
      retryHeaders.set(
        HTTP_HEADERS.AUTHORIZATION,
        `${HTTP_HEADERS.BEARER_PREFIX}${refreshed.access_token}`
      );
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
      !normalizedPath.startsWith(AUTH_ENDPOINTS.LOGIN) &&
      typeof window !== "undefined"
    ) {
      clearAuthStorage();
      if (!window.location.pathname.startsWith(APP_ROUTES.LOGIN)) {
        window.location.href = APP_ROUTES.LOGIN;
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
