"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import {
  clearAuthStorage,
  decodeTokenExpiryMs,
  getStoredOrgOverride,
  getStoredRefreshToken,
  getStoredToken,
  isTokenExpiringSoon,
  refreshSessionSingleFlight,
  setStoredOrgOverride,
  setStoredRefreshToken,
  setStoredToken,
} from "@/lib/api-client";
import { fetchMeRequest, loginRequest, logoutRequest } from "@/lib/api/auth";
import {
  APP_ROUTES,
  AUTH_EVENTS,
  MIN_PROACTIVE_REFRESH_DELAY_MS,
} from "@/lib/constants";
import { FRONTEND_ENV } from "@/lib/env";
import type { TokenPayload, UserProfile } from "@/types/auth";

interface AuthContextValue {
  user: UserProfile | null;
  loading: boolean;
  selectedOrgId: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  setSuperAdminOrgOverride: (orgId: string | null) => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedOrgId, setSelectedOrgId] = useState<string | null>(null);

  const applyAuthenticatedUser = useCallback((profile: UserProfile) => {
    setUser(profile);
    setSelectedOrgId(profile.role === "super_admin" ? getStoredOrgOverride() : null);
  }, []);

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    const refreshToken = getStoredRefreshToken();
    if (!token && !refreshToken) {
      setUser(null);
      setLoading(false);
      return;
    }

    try {
      if ((!token || isTokenExpiringSoon(token, FRONTEND_ENV.TOKEN_EXPIRE_SKEW_MS)) && refreshToken) {
        const refreshed = await refreshSessionSingleFlight();
        if (refreshed) {
          applyAuthenticatedUser(refreshed.user);
          return;
        }
        clearAuthStorage();
        setUser(null);
        setSelectedOrgId(null);
        return;
      }

      const res = await fetchMeRequest();
      applyAuthenticatedUser(res.data);
    } catch {
      clearAuthStorage();
      setUser(null);
      setSelectedOrgId(null);
    } finally {
      setLoading(false);
    }
  }, [applyAuthenticatedUser]);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  useEffect(() => {
    const handleRefreshed = (event: Event) => {
      const custom = event as CustomEvent<TokenPayload>;
      if (custom.detail?.user) {
        applyAuthenticatedUser(custom.detail.user);
      }
    };
    const handleCleared = () => {
      setUser(null);
      setSelectedOrgId(null);
    };
    window.addEventListener(AUTH_EVENTS.REFRESHED, handleRefreshed);
    window.addEventListener(AUTH_EVENTS.CLEARED, handleCleared);
    return () => {
      window.removeEventListener(AUTH_EVENTS.REFRESHED, handleRefreshed);
      window.removeEventListener(AUTH_EVENTS.CLEARED, handleCleared);
    };
  }, [applyAuthenticatedUser]);

  useEffect(() => {
    if (!user) return;

    const scheduleProactiveRefresh = () => {
      const token = getStoredToken();
      const refreshToken = getStoredRefreshToken();
      if (!token || !refreshToken) return undefined;
      const expMs = decodeTokenExpiryMs(token);
      if (expMs === null) return undefined;

      const delayMs = Math.max(
        MIN_PROACTIVE_REFRESH_DELAY_MS,
        expMs - Date.now() - FRONTEND_ENV.TOKEN_REFRESH_BUFFER_MS
      );
      return window.setTimeout(() => {
        void refreshSessionSingleFlight();
      }, delayMs);
    };

    const timerId = scheduleProactiveRefresh();
    const handleVisibilityChange = () => {
      if (document.visibilityState === "visible") {
        const token = getStoredToken();
        if (
          getStoredRefreshToken() &&
          isTokenExpiringSoon(token, FRONTEND_ENV.TOKEN_VISIBILITY_BUFFER_MS)
        ) {
          void refreshSessionSingleFlight();
        }
      }
    };

    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => {
      if (timerId !== undefined) window.clearTimeout(timerId);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [user]);

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await loginRequest(email, password);
      setStoredToken(res.data.access_token);
      setStoredRefreshToken(res.data.refresh_token);
      if (res.data.user.role !== "super_admin") {
        setStoredOrgOverride(null);
        setSelectedOrgId(null);
      }
      applyAuthenticatedUser(res.data.user);
      router.push(APP_ROUTES.DASHBOARD);
    },
    [applyAuthenticatedUser, router]
  );

  const logout = useCallback(async () => {
    try {
      await logoutRequest();
    } catch {
      // Ignore network errors on logout cleanup
    }
    clearAuthStorage();
    setSelectedOrgId(null);
    setUser(null);
    router.push(APP_ROUTES.LOGIN);
  }, [router]);

  const setSuperAdminOrgOverride = useCallback((orgId: string | null) => {
    setStoredOrgOverride(orgId);
    setSelectedOrgId(orgId);
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        selectedOrgId,
        login,
        logout,
        setSuperAdminOrgOverride,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
