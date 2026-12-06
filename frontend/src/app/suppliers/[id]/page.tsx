"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Mail, Phone } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { getSupplierDetail } from "@/lib/api/suppliers";
import type { SupplierDetail } from "@/types/supplier";

export default function SupplierDetailPage() {
  const params = useParams<{ id: string }>();
  const [detail, setDetail] = useState<SupplierDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDetail = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getSupplierDetail(params.id);
      setDetail(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load supplier.");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (params.id) {
      void loadDetail();
    }
  }, [params.id, loadDetail]);

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <Link
          href="/suppliers"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Suppliers
        </Link>

        {error ? <ErrorBanner message={error} onRetry={() => void loadDetail()} /> : null}

        {loading || !detail ? (
          <TableSkeleton rows={5} />
        ) : (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2.5">
                  <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
                    {detail.supplier.name}
                  </h1>
                  <StatusBadge label={detail.supplier.code} tone="neutral" />
                  <StatusBadge
                    label={`${detail.supplier.risk_level} risk`}
                    tone={
                      detail.supplier.risk_level === "low"
                        ? "success"
                        : detail.supplier.risk_level === "medium"
                        ? "warning"
                        : "danger"
                    }
                  />
                </div>
                <p className="mt-1 text-sm text-slate-500">{detail.supplier.notes || "Authorized vendor profile"}</p>
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-4">
              <Card className="p-4">
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  Quality Rating
                </div>
                <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                  {detail.supplier.quality_rating} / 5.00
                </div>
              </Card>
              <Card className="p-4">
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  Delivery Score
                </div>
                <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                  {detail.supplier.delivery_performance_score}%
                </div>
              </Card>
              <Card className="p-4">
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  Default Lead Time
                </div>
                <div className="mt-1 text-2xl font-semibold tabular-nums text-slate-900">
                  {detail.supplier.default_lead_time_days} days
                </div>
              </Card>
              <Card className="p-4">
                <div className="text-xs font-medium uppercase tracking-wider text-slate-500">
                  Payment Terms
                </div>
                <div className="mt-1 text-2xl font-semibold text-slate-900">
                  {detail.supplier.payment_terms}
                </div>
              </Card>
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
              <Card className="p-5">
                <h2 className="text-sm font-semibold text-slate-900">Contact & Categories</h2>
                <div className="mt-3 space-y-2 text-sm text-slate-700">
                  <div>Primary Contact: {detail.supplier.contact_name}</div>
                  <div className="flex items-center gap-2">
                    <Mail className="h-4 w-4 text-slate-400" />
                    <span>{detail.supplier.contact_email}</span>
                  </div>
                  {detail.supplier.contact_phone ? (
                    <div className="flex items-center gap-2">
                      <Phone className="h-4 w-4 text-slate-400" />
                      <span>{detail.supplier.contact_phone}</span>
                    </div>
                  ) : null}
                  <div className="flex flex-wrap gap-1.5 pt-2">
                    {detail.supplier.categories.map((cat) => (
                      <StatusBadge key={cat} label={cat} tone="accent" />
                    ))}
                  </div>
                </div>
              </Card>

              <Card className="p-5">
                <h2 className="text-sm font-semibold text-slate-900">
                  Supplied Products Catalog ({detail.supplier.supplied_products.length})
                </h2>
                {detail.supplier.supplied_products.length === 0 ? (
                  <p className="mt-3 text-sm text-slate-500">No catalog items recorded yet.</p>
                ) : (
                  <ul className="mt-3 divide-y divide-slate-200 text-sm">
                    {detail.supplier.supplied_products.map((p, idx) => (
                      <li key={idx} className="flex items-center justify-between py-2">
                        <div>
                          <div className="font-medium text-slate-900">{p.name}</div>
                          {p.sku ? <div className="text-xs text-slate-500">SKU: {p.sku}</div> : null}
                        </div>
                        {p.unit_price_hint ? (
                          <span className="tabular-nums text-slate-700">${p.unit_price_hint}</span>
                        ) : null}
                      </li>
                    ))}
                  </ul>
                )}
              </Card>
            </div>

            <Card className="p-5">
              <h2 className="text-sm font-semibold text-slate-900">
                Historical Quotations & Purchase Orders
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Quotations: {detail.history.total_quotations} | Purchase Orders:{" "}
                {detail.history.total_purchase_orders} | Total Spend: ${detail.history.total_spend}
              </p>
            </Card>
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
