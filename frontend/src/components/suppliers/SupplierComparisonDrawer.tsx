"use client";

import React from "react";
import { Award, X } from "lucide-react";

import { StatusBadge } from "@/components/ui";
import type { SupplierCompareResponse } from "@/types/supplier";

export function SupplierComparisonDrawer({
  comparison,
  onClose,
}: {
  comparison: SupplierCompareResponse;
  onClose: () => void;
}) {
  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/40">
      <div className="flex h-full w-full max-w-3xl flex-col bg-white shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Supplier Profile Comparison
            </h2>
            <p className="text-xs text-slate-500">
              Deterministic multi-attribute benchmark across selected vendors.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded p-1 text-slate-500 hover:bg-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="flex-1 overflow-auto p-6">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wider text-slate-500">
                <th className="px-3 py-2">Metric</th>
                {comparison.items.map((item) => (
                  <th key={item.supplier.id} className="px-3 py-2 text-slate-900">
                    <div className="flex items-center gap-1.5">
                      <span>{item.supplier.name}</span>
                      {item.supplier.id === comparison.best_overall_supplier_id ? (
                        <Award className="h-4 w-4 text-teal-700" />
                      ) : null}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Rank & Score</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5 tabular-nums">
                    <StatusBadge
                      label={`#${item.rank} (${item.composite_profile_score})`}
                      tone={item.rank === 1 ? "success" : "neutral"}
                    />
                  </td>
                ))}
              </tr>
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Quality Rating</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5 tabular-nums">
                    {item.supplier.quality_rating} / 5.00
                  </td>
                ))}
              </tr>
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Delivery Performance</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5 tabular-nums">
                    {item.supplier.delivery_performance_score}%
                  </td>
                ))}
              </tr>
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Default Lead Time</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5 tabular-nums">
                    {item.supplier.default_lead_time_days} days
                  </td>
                ))}
              </tr>
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Payment Terms</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5">
                    {item.supplier.payment_terms}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="px-3 py-2.5 font-medium text-slate-600">Risk Level</td>
                {comparison.items.map((item) => (
                  <td key={item.supplier.id} className="px-3 py-2.5">
                    <StatusBadge
                      label={item.supplier.risk_level}
                      tone={
                        item.supplier.risk_level === "low"
                          ? "success"
                          : item.supplier.risk_level === "medium"
                          ? "warning"
                          : "danger"
                      }
                    />
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
