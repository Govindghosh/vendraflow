import Link from "next/link";
import { ArrowRight, ShieldCheck } from "lucide-react";

import { AppShell } from "@/components/layout/AppShell";
import { Card, StatusBadge } from "@/components/ui";
import { APP_ROUTES } from "@/lib/constants";
import { FRONTEND_ENV } from "@/lib/env";

export default function HomePage() {
  return (
    <AppShell>
      <div className="mx-auto max-w-4xl space-y-6">
        <Card className="p-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <StatusBadge label="Platform Ready" tone="accent" />
              <h1 className="mt-3 text-2xl font-semibold tracking-tight text-slate-900">
                {FRONTEND_ENV.APP_NAME} AI Procurement Workspace
              </h1>
              <p className="mt-2 text-sm text-slate-600">
                Multi-tenant procurement lifecycle with strict tenant isolation, hybrid RAG policy
                verification, deterministic financial scoring, and Human-in-the-Loop purchase order
                approval.
              </p>
            </div>
            <ShieldCheck className="h-8 w-8 shrink-0 text-teal-700" />
          </div>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              href={APP_ROUTES.LOGIN}
              className="inline-flex items-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
            >
              Sign In / Demo Role Switcher
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href={APP_ROUTES.DASHBOARD}
              className="inline-flex items-center gap-2 rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Executive Dashboard
            </Link>
          </div>
        </Card>
      </div>
    </AppShell>
  );
}
