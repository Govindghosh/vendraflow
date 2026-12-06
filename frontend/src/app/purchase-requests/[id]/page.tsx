"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, CheckCircle2, FileText, XCircle } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { getPurchaseRequestDetail, transitionPR } from "@/lib/api/purchase-requests";
import { useAuth } from "@/lib/auth-context";
import type { PRStatus, PurchaseRequestDetail } from "@/types/purchase-request";

const LIFECYCLE_STEPS: { key: PRStatus; label: string }[] = [
  { key: "draft", label: "Draft" },
  { key: "submitted", label: "Submitted" },
  { key: "under_review", label: "Under Review" },
  { key: "ai_processing", label: "AI Analysis" },
  { key: "awaiting_hitl", label: "Awaiting HITL" },
  { key: "approved", label: "Approved" },
  { key: "po_issued", label: "PO Issued" },
];

export default function PurchaseRequestDetailPage() {
  const params = useParams<{ id: string }>();
  const { user } = useAuth();
  const [pr, setPr] = useState<PurchaseRequestDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);

  const loadDetail = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getPurchaseRequestDetail(params.id);
      setPr(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load purchase request.");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (params.id) {
      void loadDetail();
    }
  }, [params.id, loadDetail]);

  async function handleTransition(action: "submit" | "review" | "approve" | "reject") {
    if (!pr) return;
    setBusy(true);
    setError(null);
    try {
      const res = await transitionPR(pr.id, action, comment);
      setPr(res.data);
      setComment("");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Action failed.");
    } finally {
      setBusy(false);
    }
  }

  const isReviewer =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "procurement_manager" ||
    user?.role === "approver";
  const isApprover =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "approver";

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <Link
          href="/purchase-requests"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Purchase Requests
        </Link>

        {error ? <ErrorBanner message={error} onRetry={() => void loadDetail()} /> : null}

        {loading || !pr ? (
          <TableSkeleton rows={6} />
        ) : (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2.5">
                  <span className="font-mono text-sm font-semibold text-teal-800">
                    {pr.pr_number}
                  </span>
                  <StatusBadge label={pr.status} tone="accent" />
                  <StatusBadge label={pr.priority} tone="neutral" />
                </div>
                <h1 className="mt-1 text-2xl font-semibold tracking-tight text-slate-900">
                  {pr.title}
                </h1>
                <p className="text-sm text-slate-500">
                  Department: {pr.department} | Expected Delivery: {pr.expected_delivery_date}
                </p>
              </div>

              <Card className="px-4 py-3 text-right">
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  Estimated Budget
                </div>
                <div className="text-xl font-semibold tabular-nums text-slate-900">
                  {pr.currency} {pr.estimated_budget}
                </div>
              </Card>
            </div>

            <Card className="p-4">
              <div className="flex flex-wrap items-center gap-2">
                {LIFECYCLE_STEPS.map((step, idx) => {
                  const active = pr.status === step.key;
                  const currentIdx = LIFECYCLE_STEPS.findIndex((s) => s.key === pr.status);
                  const passed = currentIdx > idx;
                  return (
                    <div
                      key={step.key}
                      className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
                        active
                          ? "border-teal-700 bg-teal-50 text-teal-800"
                          : passed
                          ? "border-green-200 bg-green-50 text-green-800"
                          : "border-slate-200 bg-slate-50 text-slate-500"
                      }`}
                    >
                      {step.label}
                    </div>
                  );
                })}
                {pr.status === "rejected" ? (
                  <StatusBadge label="Rejected" tone="danger" />
                ) : null}
              </div>
            </Card>

            {(pr.status === "draft" ||
              pr.status === "submitted" ||
              pr.status === "under_review" ||
              pr.status === "awaiting_hitl") && (
              <Card className="p-4">
                <div className="flex flex-wrap items-center gap-3">
                  <input
                    placeholder="Optional review / approval / rejection comment..."
                    value={comment}
                    onChange={(e) => setComment(e.target.value)}
                    className="min-w-[260px] flex-1 rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                  />
                  {pr.status === "draft" && user?.role !== "approver" ? (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => void handleTransition("submit")}
                      className="rounded-md bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800"
                    >
                      Submit Request
                    </button>
                  ) : null}
                  {pr.status === "submitted" && isReviewer ? (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => void handleTransition("review")}
                      className="rounded-md bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800"
                    >
                      Start Review
                    </button>
                  ) : null}
                  {(pr.status === "under_review" || pr.status === "awaiting_hitl") &&
                  isApprover ? (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => void handleTransition("approve")}
                      className="inline-flex items-center gap-1 rounded-md bg-green-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-green-800"
                    >
                      <CheckCircle2 className="h-4 w-4" />
                      Approve
                    </button>
                  ) : null}
                  {(pr.status === "submitted" ||
                    pr.status === "under_review" ||
                    pr.status === "awaiting_hitl") &&
                  isReviewer ? (
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => void handleTransition("reject")}
                      className="inline-flex items-center gap-1 rounded-md border border-red-300 bg-white px-3 py-1.5 text-sm font-medium text-red-700 hover:bg-red-50"
                    >
                      <XCircle className="h-4 w-4" />
                      Reject
                    </button>
                  ) : null}
                </div>
              </Card>
            )}

            <div className="grid gap-6 lg:grid-cols-3">
              <Card className="overflow-hidden lg:col-span-2">
                <div className="border-b border-slate-200 bg-slate-50 px-4 py-3 text-sm font-semibold text-slate-900">
                  Requested Line Items ({pr.line_items.length})
                </div>
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-4 py-2">Item</th>
                      <th className="px-4 py-2">Spec</th>
                      <th className="px-4 py-2 text-right">Qty</th>
                      <th className="px-4 py-2 text-right">Target Price</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {pr.line_items.map((item) => (
                      <tr key={item.id}>
                        <td className="px-4 py-2.5 font-medium text-slate-900">
                          {item.item_name}
                        </td>
                        <td className="px-4 py-2.5 text-slate-600">{item.sku_or_spec || "-"}</td>
                        <td className="px-4 py-2.5 text-right tabular-nums">
                          {item.quantity} {item.unit}
                        </td>
                        <td className="px-4 py-2.5 text-right tabular-nums">
                          {pr.currency} {item.target_unit_price}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Card>

              <Card className="p-4">
                <h2 className="text-sm font-semibold text-slate-900">
                  Justification & Supporting Docs
                </h2>
                <p className="mt-2 text-sm text-slate-600">
                  {pr.justification || "No justification provided."}
                </p>
                {pr.supporting_notes ? (
                  <p className="mt-2 text-xs text-slate-500">Notes: {pr.supporting_notes}</p>
                ) : null}
                {pr.supporting_docs.length > 0 ? (
                  <ul className="mt-3 space-y-1.5">
                    {pr.supporting_docs.map((doc, idx) => (
                      <li
                        key={idx}
                        className="flex items-center gap-2 rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs text-slate-700"
                      >
                        <FileText className="h-3.5 w-3.5 text-teal-700" />
                        <span>{doc.name}</span>
                      </li>
                    ))}
                  </ul>
                ) : null}
              </Card>
            </div>

            <Card className="p-4">
              <h2 className="text-sm font-semibold text-slate-900">
                Quotations & AI Workflow Workspace
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Quotation upload & extraction (M4) and LangGraph multi-agent comparison (M5)
                attach directly to this PR workspace.
              </p>
            </Card>

            <Card className="p-4">
              <h2 className="text-sm font-semibold text-slate-900">Status Audit History</h2>
              <div className="mt-3 space-y-2">
                {pr.status_history.map((h) => (
                  <div
                    key={h.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs"
                  >
                    <div>
                      <span className="font-semibold text-slate-900">
                        {h.from_status ?? "init"} -&gt; {h.to_status}
                      </span>
                      <span className="ml-2 text-slate-600">{h.comment}</span>
                    </div>
                    <span className="tabular-nums text-slate-500">
                      {new Date(h.created_at).toLocaleString()}
                    </span>
                  </div>
                ))}
              </div>
            </Card>
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
