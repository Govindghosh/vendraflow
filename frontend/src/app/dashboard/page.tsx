"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, ShieldCheck } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, StatusBadge } from "@/components/ui";
import { useAuth } from "@/lib/auth-context";

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Executive Dashboard
            </h1>
            <p className="text-sm text-slate-500">
              Signed in as {user?.full_name} ({user?.organization_name})
            </p>
          </div>
          <StatusBadge label="M1 Auth & RBAC Active" tone="success" />
        </div>

        <Card className="p-6">
          <div className="flex items-start gap-3">
            <ShieldCheck className="mt-0.5 h-5 w-5 text-teal-700" />
            <div>
              <h2 className="text-sm font-semibold text-slate-900">
                Multi-Tenant Session Verified
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Executive KPIs, spend charts, and AI telemetry metrics will populate here as M2-M7
                modules come online.
              </p>
              <div className="mt-4 flex gap-3">
                <Link
                  href="/settings/team"
                  className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800"
                >
                  Open Team & Orgs
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </AuthenticatedShell>
  );
}
