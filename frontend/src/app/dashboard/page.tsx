"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  Building2,
  ClipboardList,
  Clock,
  Cpu,
  DollarSign,
  FileCheck2,
  ShieldAlert,
  TrendingDown,
} from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { getDashboardSummary } from "@/lib/api/dashboard";
import { useAuth } from "@/lib/auth-context";
import type { DashboardSummary } from "@/types/dashboard-obs";

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadSummary = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getDashboardSummary();
      setData(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load dashboard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      void loadSummary();
    }
  }, [user, loadSummary]);

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Executive Procurement Dashboard
            </h1>
            <p className="text-sm text-slate-500">
              Tenant-isolated procurement spend, savings, approval pipeline, and AI telemetry for{" "}
              {user?.organization_name}.
            </p>
          </div>
          {data && data.injection_attempts_blocked > 0 ? (
            <StatusBadge
              label={`${data.injection_attempts_blocked} Injection Attempt(s) Blocked`}
              tone="danger"
            />
          ) : null}
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadSummary()} /> : null}

        {loading || !data ? (
          <TableSkeleton rows={6} />
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Total Purchase Requests</span>
                  <ClipboardList className="h-4 w-4 text-slate-400" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  {data.total_purchase_requests}
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Active Suppliers</span>
                  <Building2 className="h-4 w-4 text-slate-400" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  {data.active_suppliers}
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Pending Approvals</span>
                  <Clock className="h-4 w-4 text-amber-500" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-amber-700">
                  {data.pending_approvals}
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Approved Purchase Orders</span>
                  <FileCheck2 className="h-4 w-4 text-teal-700" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  {data.approved_purchase_orders}
                </div>
              </Card>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Total Procurement Expenses</span>
                  <DollarSign className="h-4 w-4 text-slate-400" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  ${data.total_procurement_expenses}
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Estimated Savings</span>
                  <TrendingDown className="h-4 w-4 text-green-600" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-green-700">
                  ${data.estimated_savings}
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>AI Requests & Tokens</span>
                  <Cpu className="h-4 w-4 text-indigo-600" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  {data.ai_requests}
                </div>
                <div className="mt-0.5 text-xs tabular-nums text-slate-500">
                  {data.token_consumption.toLocaleString()} tokens consumed
                </div>
              </Card>
              <Card className="p-4">
                <div className="flex items-center justify-between text-xs font-medium uppercase tracking-wider text-slate-500">
                  <span>Estimated AI Cost & Latency</span>
                  <Activity className="h-4 w-4 text-slate-400" />
                </div>
                <div className="mt-2 text-2xl font-semibold tabular-nums text-slate-900">
                  ${data.estimated_ai_costs_usd}
                </div>
                <div className="mt-0.5 text-xs tabular-nums text-slate-500">
                  Avg {data.average_processing_time_ms} ms | {data.failed_ai_requests} failed
                </div>
              </Card>
            </div>

            <div className="grid gap-6 lg:grid-cols-12">
              <Card className="p-5 lg:col-span-7">
                <div className="flex items-center justify-between">
                  <h2 className="text-sm font-semibold text-slate-900">
                    Pending HITL Approval Queue ({data.pending_hitl_queue.length})
                  </h2>
                  <Link
                    href="/workflows?status=paused_hitl"
                    className="text-xs font-medium text-teal-700 hover:underline"
                  >
                    View All -&gt;
                  </Link>
                </div>
                {data.pending_hitl_queue.length === 0 ? (
                  <p className="mt-3 text-sm text-slate-500">
                    No AI workflows currently awaiting human review.
                  </p>
                ) : (
                  <div className="mt-3 divide-y divide-slate-200">
                    {data.pending_hitl_queue.map((item) => (
                      <div
                        key={item.workflow_run_id}
                        className="flex flex-wrap items-center justify-between gap-2 py-2.5 text-xs"
                      >
                        <div>
                          <span className="font-mono font-semibold text-teal-800">
                            {item.pr_number}
                          </span>{" "}
                          <span className="font-medium text-slate-900">{item.pr_title}</span>
                          <div className="text-slate-500 tabular-nums">
                            Budget: ${item.estimated_budget}
                            {item.recommended_total
                              ? ` | Recommended Quote: $${item.recommended_total}`
                              : ""}
                          </div>
                        </div>
                        <Link
                          href={`/workflows/${item.workflow_run_id}`}
                          className="rounded-md bg-teal-700 px-3 py-1.5 font-medium text-white hover:bg-teal-800"
                        >
                          Review & Approve
                        </Link>
                      </div>
                    ))}
                  </div>
                )}
              </Card>

              <Card className="p-5 lg:col-span-5">
                <h2 className="text-sm font-semibold text-slate-900">
                  Purchase Request Lifecycle Breakdown
                </h2>
                <div className="mt-3 space-y-2.5">
                  {Object.entries(data.pr_status_breakdown).map(([status, count]) => {
                    const pct =
                      data.total_purchase_requests > 0
                        ? Math.round((count / data.total_purchase_requests) * 100)
                        : 0;
                    return (
                      <div key={status} className="text-xs">
                        <div className="flex justify-between font-medium text-slate-700">
                          <span>{status}</span>
                          <span className="tabular-nums">
                            {count} ({pct}%)
                          </span>
                        </div>
                        <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                          <div
                            className="h-full rounded-full bg-teal-700"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
                <div className="mt-4 flex items-center gap-2 rounded border border-slate-200 bg-slate-50 p-2.5 text-xs text-slate-600">
                  <ShieldAlert className="h-4 w-4 shrink-0 text-teal-700" />
                  <span>
                    <Link href="/observability" className="font-medium text-teal-800 hover:underline">
                      Open AI Observability Inspector
                    </Link>{" "}
                    for model traces, fallbacks, and security flags.
                  </span>
                </div>
              </Card>
            </div>
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
