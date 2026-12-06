"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ClipboardList, Plus, Search } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { listPurchaseRequests } from "@/lib/api/purchase-requests";
import { useAuth } from "@/lib/auth-context";
import type { PRPriority, PRStatus, PurchaseRequest } from "@/types/purchase-request";

const STATUS_TABS: { value: PRStatus | ""; label: string }[] = [
  { value: "", label: "All" },
  { value: "draft", label: "Draft" },
  { value: "submitted", label: "Submitted" },
  { value: "under_review", label: "Under Review" },
  { value: "awaiting_hitl", label: "Awaiting HITL" },
  { value: "approved", label: "Approved" },
  { value: "po_issued", label: "PO Issued" },
  { value: "rejected", label: "Rejected" },
];

function prStatusTone(status: PRStatus) {
  if (status === "approved" || status === "po_issued") return "success" as const;
  if (status === "rejected") return "danger" as const;
  if (status === "awaiting_hitl" || status === "under_review") return "warning" as const;
  if (status === "submitted" || status === "ai_processing") return "info" as const;
  return "neutral" as const;
}

export default function PurchaseRequestsPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<PurchaseRequest[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [statusFilter, setStatusFilter] = useState<PRStatus | "">("");
  const [priorityFilter, setPriorityFilter] = useState<PRPriority | "">("");
  const [q, setQ] = useState("");

  const canCreate = user?.role !== "approver";

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listPurchaseRequests({
        status: statusFilter,
        priority: priorityFilter,
        q: q || undefined,
      });
      setItems(res.data);
      setTotal(res.meta.total ?? res.data.length);
    } catch (err) {
      setError(
        err instanceof ApiClientError ? err.message : "Failed to load purchase requests."
      );
    } finally {
      setLoading(false);
    }
  }, [statusFilter, priorityFilter, q]);

  useEffect(() => {
    if (user) {
      void loadData();
    }
  }, [user, loadData]);

  return (
    <AuthenticatedShell>
      <div className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Purchase Requests
            </h1>
            <p className="text-sm text-slate-500">
              Track requisition drafts, reviews, AI supplier analysis, and approvals ({total}).
            </p>
          </div>
          {canCreate ? (
            <Link
              href="/purchase-requests/new"
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white hover:bg-teal-800"
            >
              <Plus className="h-4 w-4" />
              New Purchase Request
            </Link>
          ) : null}
        </div>

        <div className="flex flex-wrap gap-1.5">
          {STATUS_TABS.map((tab) => (
            <button
              key={tab.label}
              type="button"
              onClick={() => setStatusFilter(tab.value)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                statusFilter === tab.value
                  ? "bg-teal-700 text-white"
                  : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <Card className="p-4">
          <div className="grid gap-3 sm:grid-cols-3">
            <div className="relative sm:col-span-2">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                placeholder="Search PR number, title, department..."
                value={q}
                onChange={(e) => setQ(e.target.value)}
                className="w-full rounded-md border border-slate-300 py-1.5 pl-9 pr-3 text-sm"
              />
            </div>
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value as PRPriority | "")}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="">All Priorities</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>
        </Card>

        {error ? <ErrorBanner message={error} onRetry={() => void loadData()} /> : null}

        {loading ? (
          <TableSkeleton rows={6} />
        ) : items.length === 0 ? (
          <EmptyState
            icon={<ClipboardList className="h-8 w-8" />}
            title="No purchase requests found"
            description="Create a new purchase request or clear active filters."
          />
        ) : (
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs font-medium uppercase tracking-wider text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">PR Number</th>
                    <th className="px-4 py-2.5">Title</th>
                    <th className="px-4 py-2.5">Department</th>
                    <th className="px-4 py-2.5">Priority</th>
                    <th className="px-4 py-2.5 text-right">Budget</th>
                    <th className="px-4 py-2.5">Expected Delivery</th>
                    <th className="px-4 py-2.5">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {items.map((pr) => (
                    <tr key={pr.id} className="hover:bg-slate-50">
                      <td className="px-4 py-2.5 font-mono text-xs font-semibold text-teal-800">
                        <Link href={`/purchase-requests/${pr.id}`} className="hover:underline">
                          {pr.pr_number}
                        </Link>
                      </td>
                      <td className="px-4 py-2.5 font-medium text-slate-900">
                        <Link href={`/purchase-requests/${pr.id}`} className="hover:underline">
                          {pr.title}
                        </Link>
                      </td>
                      <td className="px-4 py-2.5 text-slate-600">{pr.department}</td>
                      <td className="px-4 py-2.5">
                        <StatusBadge
                          label={pr.priority}
                          tone={
                            pr.priority === "critical" || pr.priority === "high"
                              ? "warning"
                              : "neutral"
                          }
                        />
                      </td>
                      <td className="px-4 py-2.5 text-right tabular-nums font-medium">
                        {pr.currency} {pr.estimated_budget}
                      </td>
                      <td className="px-4 py-2.5 tabular-nums text-slate-600">
                        {pr.expected_delivery_date}
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge label={pr.status} tone={prStatusTone(pr.status)} />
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
