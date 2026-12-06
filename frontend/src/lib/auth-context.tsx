"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import {
  getStoredOrgOverride,
  getStoredToken,
  setStoredOrgOverride,
  setStoredToken,
} from "@/lib/api-client";
import { fetchMeRequest, loginRequest, logoutRequest } from "@/lib/api/auth";
import type { UserProfile } from "@/types/auth";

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

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await fetchMeRequest();
      setUser(res.data);
      setSelectedOrgId(
        res.data.role === "super_admin" ? getStoredOrgOverride() : null
      );
    } catch {
      setStoredToken(null);
      setStoredOrgOverride(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await loginRequest(email, password);
      setStoredToken(res.data.access_token);
      if (res.data.user.role !== "super_admin") {
        setStoredOrgOverride(null);
        setSelectedOrgId(null);
      }
      setUser(res.data.user);
      router.push("/dashboard");
    },
    [router]
  );

  const logout = useCallback(async () => {
    try {
      await logoutRequest();
    } catch {
      // Ignore network errors on logout cleanup
    }
    setStoredToken(null);
    setStoredOrgOverride(null);
    setSelectedOrgId(null);
    setUser(null);
    router.push("/login");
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
