"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Building2, LogOut, Shield, Users } from "lucide-react";

import { AppShell } from "@/components/layout/AppShell";
import { StatusBadge } from "@/components/ui";
import { listOrganizations } from "@/lib/api/admin";
import { useAuth } from "@/lib/auth-context";
import type { Organization } from "@/types/auth";

const ROLE_LABELS: Record<string, string> = {
  super_admin: "Super Admin",
  org_admin: "Org Admin",
  procurement_manager: "Procurement Manager",
  employee: "Employee",
  approver: "Approver",
};

export function AuthenticatedShell({ children }: { children: React.ReactNode }) {
  const { user, loading, logout, selectedOrgId, setSuperAdminOrgOverride } = useAuth();
  const router = useRouter();
  const [orgs, setOrgs] = useState<Organization[]>([]);

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, user, router]);

  useEffect(() => {
    if (user?.role === "super_admin") {
      listOrganizations()
        .then((res) => setOrgs(res.data))
        .catch(() => setOrgs([]));
    }
  }, [user]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Verifying workspace session...
      </div>
    );
  }

  const topbarRight = (
    <div className="flex items-center gap-2.5">
      {user.role === "super_admin" ? (
        <div className="flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2 py-1">
          <Building2 className="h-3.5 w-3.5 text-teal-700" />
          <select
            aria-label="Scope organization"
            value={selectedOrgId ?? ""}
            onChange={(e) => {
              setSuperAdminOrgOverride(e.target.value || null);
              window.location.reload();
            }}
            className="bg-transparent text-xs font-medium text-slate-800 focus:outline-none"
          >
            <option value="">All Organizations (Global)</option>
            {orgs.map((o) => (
              <option key={o.id} value={o.id}>
                {o.name}
              </option>
            ))}
          </select>
        </div>
      ) : (
        <span className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700">
          <Building2 className="h-3.5 w-3.5 text-slate-500" />
          {user.organization_name}
        </span>
      )}

      <div className="hidden items-center gap-2 sm:flex">
        <span className="text-xs font-medium text-slate-800">{user.full_name}</span>
        <StatusBadge label={ROLE_LABELS[user.role] ?? user.role} tone="accent" />
      </div>

      <Link
        href="/login"
        title="Switch Demo Role"
        className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
      >
        <Users className="h-3.5 w-3.5" />
        <span className="hidden md:inline">Switch Role</span>
      </Link>

      <button
        type="button"
        onClick={() => void logout()}
        className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
      >
        <LogOut className="h-3.5 w-3.5" />
        <span className="hidden sm:inline">Sign Out</span>
      </button>
    </div>
  );

  return (
    <AppShell topbarRight={topbarRight}>
      {user.role === "super_admin" && !selectedOrgId ? (
        <div className="mb-4 flex items-center gap-2 rounded-md border border-indigo-200 bg-indigo-50 px-3 py-2 text-xs text-indigo-800">
          <Shield className="h-4 w-4 shrink-0" />
          <span>
            Super Admin Global View active. Use the organization selector in the top bar to scope
            tenant views.
          </span>
        </div>
      ) : null}
      {children}
    </AppShell>
  );
}
