"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Lock, Printer } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { getPurchaseOrder } from "@/lib/api/purchase-orders";
import type { PurchaseOrder } from "@/types/hitl-po";

export default function PurchaseOrderDetailPage() {
  const params = useParams<{ id: string }>();
  const [po, setPo] = useState<PurchaseOrder | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadPo = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getPurchaseOrder(params.id);
      setPo(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load purchase order.");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (params.id) {
      void loadPo();
    }
  }, [params.id, loadPo]);

  const snap = po?.immutable_snapshot;

  return (
    <AuthenticatedShell>
      <div className="mx-auto max-w-4xl space-y-6">
        <div className="no-print flex items-center justify-between">
          <Link
            href="/purchase-orders"
            className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
          >
            <ArrowLeft className="h-4 w-4" />
            Back to Purchase Orders
          </Link>
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <Printer className="h-3.5 w-3.5" />
            Print / Export PDF
          </button>
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadPo()} /> : null}

        {loading || !po ? (
          <TableSkeleton rows={6} />
        ) : (
          <Card className="space-y-6 p-6">
            <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-200 pb-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xl font-bold text-slate-900">
                    {po.po_number}
                  </span>
                  <StatusBadge label={po.status} tone="success" />
                  <span className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-50 px-2.5 py-0.5 text-xs font-medium text-slate-700">
                    <Lock className="h-3 w-3 text-teal-700" />
                    Immutable Snapshot
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Issued: {new Date(po.issued_at).toLocaleString()} | PR:{" "}
                  {snap?.purchase_request?.pr_number} ({snap?.purchase_request?.title})
                </p>
              </div>
              <div className="text-right">
                <div className="text-xs uppercase text-slate-500">Grand Total</div>
                <div className="text-2xl font-bold tabular-nums text-slate-900">
                  {po.currency} {po.grand_total}
                </div>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-md border border-slate-200 bg-slate-50 p-4 text-xs">
                <div className="font-semibold uppercase tracking-wider text-slate-500">
                  Frozen Supplier Snapshot
                </div>
                <div className="mt-2 text-sm font-semibold text-slate-900">
                  {snap?.supplier_snapshot?.name} ({snap?.supplier_snapshot?.code})
                </div>
                <div className="mt-1 text-slate-600">
                  Contact: {snap?.supplier_snapshot?.contact_name} (
                  {snap?.supplier_snapshot?.contact_email})
                </div>
                <div className="mt-1 text-slate-600">
                  Terms: {snap?.supplier_snapshot?.payment_terms} | Lead Time:{" "}
                  {snap?.supplier_snapshot?.delivery_lead_days} days
                </div>
              </div>

              <div className="rounded-md border border-slate-200 bg-slate-50 p-4 text-xs">
                <div className="font-semibold uppercase tracking-wider text-slate-500">
                  Approved Quotation & Determinism
                </div>
                <div className="mt-2 font-medium text-slate-900">
                  Source File: {snap?.approved_quotation?.file_name}
                </div>
                <div className="mt-1 font-mono text-[11px] text-slate-500">
                  SHA-256: {snap?.approved_quotation?.file_hash_sha256?.slice(0, 24)}...
                </div>
                <div className="mt-1 text-slate-600">
                  Approved By: {snap?.approved_by?.full_name} ({snap?.approved_by?.role})
                </div>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="px-3 py-2">Item</th>
                    <th className="px-3 py-2 text-right">Qty</th>
                    <th className="px-3 py-2 text-right">Unit Price</th>
                    <th className="px-3 py-2 text-right">Tax %</th>
                    <th className="px-3 py-2 text-right">Line + Tax</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {po.line_items.map((li) => (
                    <tr key={li.id}>
                      <td className="px-3 py-2 font-medium text-slate-900">{li.product_name}</td>
                      <td className="px-3 py-2 text-right tabular-nums">{li.quantity}</td>
                      <td className="px-3 py-2 text-right tabular-nums">${li.unit_price}</td>
                      <td className="px-3 py-2 text-right tabular-nums">
                        {li.tax_rate_percent}%
                      </td>
                      <td className="px-3 py-2 text-right tabular-nums font-medium">
                        ${li.line_total} (+${li.tax_amount})
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="flex justify-end border-t border-slate-200 pt-4 text-xs">
              <div className="w-64 space-y-1.5">
                <div className="flex justify-between">
                  <span className="text-slate-500">Subtotal</span>
                  <span className="tabular-nums font-medium">${po.subtotal}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Tax</span>
                  <span className="tabular-nums font-medium">${po.tax_amount}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Shipping</span>
                  <span className="tabular-nums font-medium">${po.shipping_cost}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Discount</span>
                  <span className="tabular-nums font-medium">-${po.discount_amount}</span>
                </div>
                <div className="flex justify-between border-t border-slate-200 pt-1.5 text-sm font-bold text-slate-900">
                  <span>Grand Total</span>
                  <span className="tabular-nums">
                    {po.currency} {po.grand_total}
                  </span>
                </div>
              </div>
            </div>

            <div className="grid gap-4 border-t border-slate-200 pt-4 sm:grid-cols-2">
              <div>
                <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Approval & Correction History
                </h2>
                <div className="mt-2 space-y-2">
                  {(snap?.approval_history ?? []).map((rev) => (
                    <div
                      key={rev.review_id}
                      className="rounded border border-slate-200 bg-slate-50 p-2.5 text-xs"
                    >
                      <div className="font-semibold text-slate-800">{rev.decision}</div>
                      <div className="text-slate-600">{rev.comments || "No comment"}</div>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Applicable Policy References
                </h2>
                <div className="mt-2 space-y-2">
                  {(snap?.policy_references ?? []).length === 0 ? (
                    <p className="text-xs text-slate-500">No external policy citations attached.</p>
                  ) : (
                    (snap?.policy_references ?? []).map((cit, idx) => (
                      <div
                        key={idx}
                        className="rounded border border-slate-200 bg-slate-50 p-2.5 text-xs"
                      >
                        <div className="font-semibold text-teal-800">
                          {cit.document_title} ({cit.section_title})
                        </div>
                        <div className="text-slate-600">{cit.excerpt}</div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </Card>
        )}
      </div>
    </AuthenticatedShell>
  );
}
