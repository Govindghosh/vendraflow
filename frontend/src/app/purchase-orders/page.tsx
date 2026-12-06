"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { FileCheck2 } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { listPurchaseOrders } from "@/lib/api/purchase-orders";
import { useAuth } from "@/lib/auth-context";
import type { PurchaseOrder } from "@/types/hitl-po";

export default function PurchaseOrdersPage() {
  const { user } = useAuth();
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadOrders = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listPurchaseOrders();
      setOrders(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load purchase orders.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      void loadOrders();
    }
  }, [user, loadOrders]);

  return (
    <AuthenticatedShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            Purchase Orders
          </h1>
          <p className="text-sm text-slate-500">
            Immutable purchase order snapshots issued after Human-in-the-Loop approval.
          </p>
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadOrders()} /> : null}

        {loading ? (
          <TableSkeleton rows={5} />
        ) : orders.length === 0 ? (
          <EmptyState
            icon={<FileCheck2 className="h-8 w-8" />}
            title="No purchase orders issued yet"
            description="Approve a paused AI workflow in the HITL Inspector to generate an immutable Purchase Order."
          />
        ) : (
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs font-medium uppercase tracking-wider text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">PO Number</th>
                    <th className="px-4 py-2.5">Supplier</th>
                    <th className="px-4 py-2.5">PR Ref</th>
                    <th className="px-4 py-2.5 text-right">Grand Total</th>
                    <th className="px-4 py-2.5">Status</th>
                    <th className="px-4 py-2.5">Issued At</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {orders.map((po) => (
                    <tr key={po.id} className="hover:bg-slate-50">
                      <td className="px-4 py-2.5 font-mono text-xs font-semibold text-teal-800">
                        <Link href={`/purchase-orders/${po.id}`} className="hover:underline">
                          {po.po_number}
                        </Link>
                      </td>
                      <td className="px-4 py-2.5 font-medium text-slate-900">
                        {po.immutable_snapshot?.supplier_snapshot?.name ?? po.supplier_id}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-xs text-slate-600">
                        {po.immutable_snapshot?.purchase_request?.pr_number ?? "-"}
                      </td>
                      <td className="px-4 py-2.5 text-right tabular-nums font-semibold">
                        {po.currency} {po.grand_total}
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge label={po.status} tone="success" />
                      </td>
                      <td className="px-4 py-2.5 text-xs tabular-nums text-slate-500">
                        {new Date(po.issued_at).toLocaleString()}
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
