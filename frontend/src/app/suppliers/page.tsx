"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Building2, GitCompareArrows, Plus, Search } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { SupplierComparisonDrawer } from "@/components/suppliers/SupplierComparisonDrawer";
import { SupplierFormModal } from "@/components/suppliers/SupplierFormModal";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { compareSuppliers, listSuppliers } from "@/lib/api/suppliers";
import { useAuth } from "@/lib/auth-context";
import { DEFAULT_PAGE_SIZES } from "@/lib/constants";
import type { RiskLevel, Supplier, SupplierCompareResponse } from "@/types/supplier";

export default function SuppliersPage() {
  const { user } = useAuth();
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [q, setQ] = useState("");
  const [riskFilter, setRiskFilter] = useState<RiskLevel | "">("");
  const [minRating, setMinRating] = useState("");
  const [paymentTerms, setPaymentTerms] = useState("");

  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [comparison, setComparison] = useState<SupplierCompareResponse | null>(null);
  const [modalSupplier, setModalSupplier] = useState<Supplier | null | undefined>(undefined);

  const canMutate =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "procurement_manager";

  const loadSuppliers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listSuppliers({
        q: q || undefined,
        risk_level: riskFilter || undefined,
        min_rating: minRating || undefined,
        payment_terms: paymentTerms || undefined,
        page_size: DEFAULT_PAGE_SIZES.SUPPLIERS_DIRECTORY,
      });
      setSuppliers(res.data);
      setTotal(res.meta.total ?? res.data.length);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load suppliers.");
    } finally {
      setLoading(false);
    }
  }, [q, riskFilter, minRating, paymentTerms]);

  useEffect(() => {
    if (user) {
      void loadSuppliers();
    }
  }, [user, loadSuppliers]);

  function toggleSelected(id: string) {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  }

  async function handleCompare() {
    if (selectedIds.length < 2) return;
    setError(null);
    try {
      const res = await compareSuppliers(selectedIds);
      setComparison(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to compare suppliers.");
    }
  }

  return (
    <AuthenticatedShell>
      <div className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              Supplier Directory
            </h1>
            <p className="text-sm text-slate-500">
              Search, evaluate, and benchmark authorized suppliers ({total} total).
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {selectedIds.length >= 2 ? (
              <button
                type="button"
                onClick={() => void handleCompare()}
                className="inline-flex items-center gap-1.5 rounded-md border border-teal-700 bg-teal-50 px-3 py-2 text-sm font-medium text-teal-800 hover:bg-teal-100"
              >
                <GitCompareArrows className="h-4 w-4" />
                Compare Selected ({selectedIds.length})
              </button>
            ) : null}
            {canMutate ? (
              <button
                type="button"
                onClick={() => setModalSupplier(null)}
                className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-sm font-medium text-white hover:bg-teal-800"
              >
                <Plus className="h-4 w-4" />
                Add Supplier
              </button>
            ) : null}
          </div>
        </div>

        <Card className="p-4">
          <div className="grid gap-3 sm:grid-cols-4">
            <div className="relative">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                placeholder="Search name, code, contact..."
                value={q}
                onChange={(e) => setQ(e.target.value)}
                className="w-full rounded-md border border-slate-300 py-1.5 pl-9 pr-3 text-sm"
              />
            </div>
            <select
              value={riskFilter}
              onChange={(e) => setRiskFilter(e.target.value as RiskLevel | "")}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="">All Risk Levels</option>
              <option value="low">Low Risk</option>
              <option value="medium">Medium Risk</option>
              <option value="high">High Risk</option>
            </select>
            <select
              value={minRating}
              onChange={(e) => setMinRating(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="">Any Rating</option>
              <option value="4.5">4.5+ Stars</option>
              <option value="4.0">4.0+ Stars</option>
              <option value="3.5">3.5+ Stars</option>
            </select>
            <select
              value={paymentTerms}
              onChange={(e) => setPaymentTerms(e.target.value)}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="">Any Payment Terms</option>
              <option value="Net 30">Net 30</option>
              <option value="Net 45">Net 45</option>
              <option value="Net 60">Net 60</option>
              <option value="Net 15">Net 15</option>
            </select>
          </div>
        </Card>

        {error ? <ErrorBanner message={error} onRetry={() => void loadSuppliers()} /> : null}

        {loading ? (
          <TableSkeleton rows={6} />
        ) : suppliers.length === 0 ? (
          <EmptyState
            icon={<Building2 className="h-8 w-8" />}
            title="No suppliers found"
            description="Adjust your search filters or register a new supplier for your organization."
          />
        ) : (
          <Card className="overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-200 bg-slate-50 text-xs font-medium uppercase tracking-wider text-slate-500">
                  <tr>
                    <th className="px-4 py-2.5">Select</th>
                    <th className="px-4 py-2.5">Supplier</th>
                    <th className="px-4 py-2.5">Categories</th>
                    <th className="px-4 py-2.5">Terms</th>
                    <th className="px-4 py-2.5 text-right">Lead Time</th>
                    <th className="px-4 py-2.5 text-right">Delivery</th>
                    <th className="px-4 py-2.5 text-right">Rating</th>
                    <th className="px-4 py-2.5">Risk</th>
                    {canMutate ? <th className="px-4 py-2.5">Actions</th> : null}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {suppliers.map((s) => (
                    <tr key={s.id} className="hover:bg-slate-50">
                      <td className="px-4 py-2.5">
                        <input
                          type="checkbox"
                          checked={selectedIds.includes(s.id)}
                          onChange={() => toggleSelected(s.id)}
                          aria-label={`Select ${s.name}`}
                        />
                      </td>
                      <td className="px-4 py-2.5">
                        <Link
                          href={`/suppliers/${s.id}`}
                          className="font-medium text-teal-800 hover:underline"
                        >
                          {s.name}
                        </Link>
                        <div className="text-xs text-slate-500">
                          {s.code} | {s.contact_name}
                        </div>
                      </td>
                      <td className="px-4 py-2.5">
                        <div className="flex flex-wrap gap-1">
                          {s.categories.slice(0, 2).map((c) => (
                            <StatusBadge key={c} label={c} tone="neutral" />
                          ))}
                        </div>
                      </td>
                      <td className="px-4 py-2.5 text-slate-700">{s.payment_terms}</td>
                      <td className="px-4 py-2.5 text-right tabular-nums">
                        {s.default_lead_time_days}d
                      </td>
                      <td className="px-4 py-2.5 text-right tabular-nums">
                        {s.delivery_performance_score}%
                      </td>
                      <td className="px-4 py-2.5 text-right tabular-nums">
                        {s.quality_rating} / 5
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge
                          label={s.risk_level}
                          tone={
                            s.risk_level === "low"
                              ? "success"
                              : s.risk_level === "medium"
                              ? "warning"
                              : "danger"
                          }
                        />
                      </td>
                      {canMutate ? (
                        <td className="px-4 py-2.5">
                          <button
                            type="button"
                            onClick={() => setModalSupplier(s)}
                            className="text-xs font-medium text-teal-700 hover:underline"
                          >
                            Edit
                          </button>
                        </td>
                      ) : null}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>

      {modalSupplier !== undefined ? (
        <SupplierFormModal
          initial={modalSupplier}
          onClose={() => setModalSupplier(undefined)}
          onSaved={() => {
            setModalSupplier(undefined);
            void loadSuppliers();
          }}
        />
      ) : null}

      {comparison ? (
        <SupplierComparisonDrawer
          comparison={comparison}
          onClose={() => setComparison(null)}
        />
      ) : null}
    </AuthenticatedShell>
  );
}
