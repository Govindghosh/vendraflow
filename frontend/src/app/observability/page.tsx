"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Activity, ShieldAlert } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { getObservabilityLogs } from "@/lib/api/dashboard";
import { useAuth } from "@/lib/auth-context";
import type { ObservabilityResponse } from "@/types/dashboard-obs";

export default function ObservabilityPage() {
  const { user } = useAuth();
  const [data, setData] = useState<ObservabilityResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [agentFilter, setAgentFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [onlyInjection, setOnlyInjection] = useState(false);

  const canView =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "procurement_manager" ||
    user?.role === "approver";

  const loadLogs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getObservabilityLogs({
        agent_name: agentFilter || undefined,
        status: statusFilter || undefined,
        injection_flagged: onlyInjection ? true : undefined,
      });
      setData(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load AI logs.");
    } finally {
      setLoading(false);
    }
  }, [agentFilter, statusFilter, onlyInjection]);

  useEffect(() => {
    if (user && canView) {
      void loadLogs();
    } else if (user) {
      setLoading(false);
    }
  }, [user, canView, loadLogs]);

  return (
    <AuthenticatedShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            AI Observability & Security Telemetry
          </h1>
          <p className="text-sm text-slate-500">
            Redacted trace telemetry: model usage, fallback rate, tokens, USD costs, latency, and
            prompt-injection alerts without exposing confidential document bodies.
          </p>
        </div>

        {!canView ? (
          <EmptyState
            icon={<ShieldAlert className="h-8 w-8 text-amber-600" />}
            title="Restricted Access"
            description="Employee accounts cannot view organizational AI execution telemetry."
          />
        ) : (
          <>
            {error ? <ErrorBanner message={error} onRetry={() => void loadLogs()} /> : null}

            {data ? (
              <div className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Requests</div>
                  <div className="mt-1 text-xl font-semibold tabular-nums">
                    {data.summary.total_requests}
                  </div>
                </Card>
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Failures</div>
                  <div className="mt-1 text-xl font-semibold tabular-nums text-red-700">
                    {data.summary.failed_requests}
                  </div>
                </Card>
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Fallbacks</div>
                  <div className="mt-1 text-xl font-semibold tabular-nums">
                    {data.summary.fallback_count}
                  </div>
                </Card>
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Injections Flagged</div>
                  <div className="mt-1 text-xl font-semibold tabular-nums text-red-700">
                    {data.summary.injection_flagged_count}
                  </div>
                </Card>
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Total Tokens</div>
                  <div className="mt-1 text-xl font-semibold tabular-nums">
                    {data.summary.total_tokens.toLocaleString()}
                  </div>
                </Card>
                <Card className="p-3.5">
                  <div className="text-[11px] uppercase text-slate-500">Cost / Avg Latency</div>
                  <div className="mt-1 text-sm font-semibold tabular-nums">
                    ${data.summary.total_cost_usd}
                  </div>
                  <div className="text-xs tabular-nums text-slate-500">
                    {data.summary.avg_latency_ms} ms
                  </div>
                </Card>
              </div>
            ) : null}

            <Card className="p-4">
              <div className="flex flex-wrap items-center gap-3">
                <select
                  value={agentFilter}
                  onChange={(e) => setAgentFilter(e.target.value)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                >
                  <option value="">All Agents / Tools</option>
                  <option value="document_extraction">document_extraction</option>
                  <option value="policy_verification">policy_verification</option>
                  <option value="supplier_comparison">supplier_comparison</option>
                  <option value="policy_rag_query">policy_rag_query</option>
                </select>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                >
                  <option value="">All Statuses</option>
                  <option value="success">Success</option>
                  <option value="failed">Failed</option>
                </select>
                <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700">
                  <input
                    type="checkbox"
                    checked={onlyInjection}
                    onChange={(e) => setOnlyInjection(e.target.checked)}
                  />
                  Injection Flagged Only
                </label>
              </div>
            </Card>

            {loading ? (
              <TableSkeleton rows={6} />
            ) : !data || data.logs.length === 0 ? (
              <EmptyState
                icon={<Activity className="h-8 w-8" />}
                title="No telemetry traces recorded"
                description="Execute an extraction, RAG query, or procurement workflow to capture traces."
              />
            ) : (
              <Card className="overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="border-b border-slate-200 bg-slate-50 uppercase text-slate-500">
                      <tr>
                        <th className="px-4 py-2.5">Timestamp</th>
                        <th className="px-4 py-2.5">Agent / Tool</th>
                        <th className="px-4 py-2.5">Model</th>
                        <th className="px-4 py-2.5 text-right">Tokens (In/Out)</th>
                        <th className="px-4 py-2.5 text-right">Cost USD</th>
                        <th className="px-4 py-2.5 text-right">Latency</th>
                        <th className="px-4 py-2.5">Status</th>
                        <th className="px-4 py-2.5">Security</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {data.logs.map((log) => (
                        <tr key={log.id} className="hover:bg-slate-50">
                          <td className="px-4 py-2 tabular-nums text-slate-500">
                            {new Date(log.created_at).toLocaleString()}
                          </td>
                          <td className="px-4 py-2 font-mono font-medium text-slate-800">
                            {log.agent_name}
                          </td>
                          <td className="px-4 py-2">
                            <span>{log.model_name}</span>
                            {log.fallback_used ? (
                              <span className="ml-1.5">
                                <StatusBadge label="Fallback" tone="warning" />
                              </span>
                            ) : null}
                          </td>
                          <td className="px-4 py-2 text-right tabular-nums">
                            {log.input_tokens} / {log.output_tokens}
                          </td>
                          <td className="px-4 py-2 text-right tabular-nums">
                            ${log.estimated_cost_usd}
                          </td>
                          <td className="px-4 py-2 text-right tabular-nums">{log.latency_ms} ms</td>
                          <td className="px-4 py-2">
                            <StatusBadge
                              label={log.status}
                              tone={log.status === "success" ? "success" : "danger"}
                            />
                          </td>
                          <td className="px-4 py-2">
                            {log.injection_flagged ? (
                              <StatusBadge label="Injection Flagged" tone="danger" />
                            ) : (
                              <StatusBadge label="Clean" tone="neutral" />
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>
            )}
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
