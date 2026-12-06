"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { GitBranch } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { listWorkflows } from "@/lib/api/workflows";
import { useAuth } from "@/lib/auth-context";
import type { WorkflowRun, WorkflowRunStatus } from "@/types/workflow";

const STATUS_TABS: { value: string; label: string }[] = [
  { value: "", label: "All Runs" },
  { value: "paused_hitl", label: "Awaiting HITL" },
  { value: "failed", label: "Failed" },
  { value: "completed", label: "Completed" },
  { value: "rejected", label: "Rejected" },
];

function wfTone(status: WorkflowRunStatus) {
  if (status === "completed") return "success" as const;
  if (status === "failed" || status === "rejected") return "danger" as const;
  if (status === "paused_hitl") return "warning" as const;
  return "info" as const;
}

export default function WorkflowsPage() {
  const { user } = useAuth();
  const [runs, setRuns] = useState<WorkflowRun[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState("");

  const loadRuns = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listWorkflows({ status: statusFilter || undefined });
      setRuns(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load workflow runs.");
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    if (user) {
      void loadRuns();
    }
  }, [user, loadRuns]);

  return (
    <AuthenticatedShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            AI Procurement Workflows & HITL Queue
          </h1>
          <p className="text-sm text-slate-500">
            Inspect LangGraph stage execution, resume failed stages, tune scoring weights, and
            approve purchase orders.
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {STATUS_TABS.map((tab) => (
            <button
              key={tab.label}
              type="button"
              onClick={() => setStatusFilter(tab.value)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium ${
                statusFilter === tab.value
                  ? "bg-teal-700 text-white"
                  : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadRuns()} /> : null}

        {loading ? (
          <TableSkeleton rows={5} />
        ) : runs.length === 0 ? (
          <EmptyState
            icon={<GitBranch className="h-8 w-8" />}
            title="No workflow runs found"
            description="Launch an AI Comparison Workflow from any Purchase Request with uploaded quotations."
          />
        ) : (
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs font-medium uppercase tracking-wider text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">Thread ID</th>
                    <th className="px-4 py-2.5">Current Stage</th>
                    <th className="px-4 py-2.5">Status</th>
                    <th className="px-4 py-2.5">Started</th>
                    <th className="px-4 py-2.5">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {runs.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50">
                      <td className="px-4 py-2.5 font-mono text-xs font-medium text-slate-800">
                        {r.thread_id}
                      </td>
                      <td className="px-4 py-2.5 text-slate-600">{r.current_stage}</td>
                      <td className="px-4 py-2.5">
                        <StatusBadge label={r.status} tone={wfTone(r.status)} />
                      </td>
                      <td className="px-4 py-2.5 text-xs tabular-nums text-slate-500">
                        {r.started_at ? new Date(r.started_at).toLocaleString() : "-"}
                      </td>
                      <td className="px-4 py-2.5">
                        <Link
                          href={`/workflows/${r.id}`}
                          className="text-xs font-medium text-teal-700 hover:underline"
                        >
                          Inspect Workflow -&gt;
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </AuthenticatedShell>
  );
}
