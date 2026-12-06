"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, Plus, Trash2 } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { createPurchaseRequest } from "@/lib/api/purchase-requests";
import type { PRPriority } from "@/types/purchase-request";

interface LineDraft {
  item_name: string;
  sku_or_spec: string;
  quantity: string;
  unit: string;
  target_unit_price: string;
}

export default function NewPurchaseRequestPage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [department, setDepartment] = useState("CNC Production");
  const [priority, setPriority] = useState<PRPriority>("medium");
  const [estimatedBudget, setEstimatedBudget] = useState("15000");
  const [expectedDate, setExpectedDate] = useState("2026-12-28");
  const [justification, setJustification] = useState("");
  const [supportingNotes, setSupportingNotes] = useState("");
  const [supportingDocName, setSupportingDocName] = useState("");
  const [lines, setLines] = useState<LineDraft[]>([
    {
      item_name: "",
      sku_or_spec: "",
      quantity: "10",
      unit: "units",
      target_unit_price: "500",
    },
  ]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function addLine() {
    setLines((prev) => [
      ...prev,
      { item_name: "", sku_or_spec: "", quantity: "1", unit: "units", target_unit_price: "100" },
    ]);
  }

  function removeLine(idx: number) {
    if (lines.length <= 1) return;
    setLines((prev) => prev.filter((_, i) => i !== idx));
  }

  function updateLine(idx: number, field: keyof LineDraft, value: string) {
    setLines((prev) => prev.map((row, i) => (i === idx ? { ...row, [field]: value } : row)));
  }

  async function submitForm(submitImmediately: boolean) {
    setError(null);
    setSubmitting(true);
    try {
      const res = await createPurchaseRequest({
        title,
        department,
        priority,
        estimated_budget: Number(estimatedBudget),
        currency: "USD",
        expected_delivery_date: expectedDate,
        justification,
        supporting_notes: supportingNotes,
        supporting_docs: supportingDocName.trim()
          ? [{ name: supportingDocName.trim(), reference_note: supportingNotes }]
          : [],
        line_items: lines.map((l) => ({
          item_name: l.item_name,
          sku_or_spec: l.sku_or_spec,
          quantity: Number(l.quantity),
          unit: l.unit,
          target_unit_price: Number(l.target_unit_price),
        })),
        submit_immediately: submitImmediately,
      });
      router.push(`/purchase-requests/${res.data.id}`);
    } catch (err) {
      setError(
        err instanceof ApiClientError ? err.message : "Failed to create purchase request."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthenticatedShell>
      <div className="mx-auto max-w-4xl space-y-5">
        <Link
          href="/purchase-requests"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Purchase Requests
        </Link>

        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            New Purchase Request
          </h1>
          <p className="text-sm text-slate-500">
            Specify required items, quantities, target budget, and expected delivery date.
          </p>
        </div>

        {error ? <ErrorBanner message={error} /> : null}

        <Card className="p-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label className="text-xs font-medium text-slate-600">Request Title</label>
              <input
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Q4 CNC Carbide Tooling Replenishment"
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">Department</label>
              <input
                required
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">Priority</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value as PRPriority)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">Estimated Budget (USD)</label>
              <input
                required
                type="number"
                step="0.01"
                value={estimatedBudget}
                onChange={(e) => setEstimatedBudget(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm tabular-nums"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">Expected Delivery Date</label>
              <input
                required
                type="date"
                value={expectedDate}
                onChange={(e) => setExpectedDate(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div className="sm:col-span-2">
              <label className="text-xs font-medium text-slate-600">Business Justification</label>
              <textarea
                rows={2}
                value={justification}
                onChange={(e) => setJustification(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">
                Supporting Document Name (Optional)
              </label>
              <input
                value={supportingDocName}
                onChange={(e) => setSupportingDocName(e.target.value)}
                placeholder="BOM-Q4-2026.pdf"
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-600">Supporting Notes</label>
              <input
                value={supportingNotes}
                onChange={(e) => setSupportingNotes(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="mt-6 border-t border-slate-200 pt-5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-900">Required Line Items</h2>
              <button
                type="button"
                onClick={addLine}
                className="inline-flex items-center gap-1 rounded-md border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <Plus className="h-3.5 w-3.5" />
                Add Item
              </button>
            </div>

            <div className="mt-3 space-y-3">
              {lines.map((line, idx) => (
                <div
                  key={idx}
                  className="grid items-end gap-2 rounded-md border border-slate-200 bg-slate-50 p-3 sm:grid-cols-12"
                >
                  <div className="sm:col-span-4">
                    <label className="text-xs text-slate-500">Item Name</label>
                    <input
                      required
                      value={line.item_name}
                      onChange={(e) => updateLine(idx, "item_name", e.target.value)}
                      className="mt-1 w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                    />
                  </div>
                  <div className="sm:col-span-3">
                    <label className="text-xs text-slate-500">SKU / Spec</label>
                    <input
                      value={line.sku_or_spec}
                      onChange={(e) => updateLine(idx, "sku_or_spec", e.target.value)}
                      className="mt-1 w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="text-xs text-slate-500">Qty</label>
                    <input
                      type="number"
                      step="0.01"
                      value={line.quantity}
                      onChange={(e) => updateLine(idx, "quantity", e.target.value)}
                      className="mt-1 w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm tabular-nums"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="text-xs text-slate-500">Target Price</label>
                    <input
                      type="number"
                      step="0.01"
                      value={line.target_unit_price}
                      onChange={(e) => updateLine(idx, "target_unit_price", e.target.value)}
                      className="mt-1 w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-sm tabular-nums"
                    />
                  </div>
                  <div className="flex justify-end sm:col-span-1">
                    <button
                      type="button"
                      onClick={() => removeLine(idx)}
                      disabled={lines.length <= 1}
                      className="rounded p-1.5 text-slate-400 hover:text-red-600 disabled:opacity-40"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6 flex justify-end gap-3">
            <button
              type="button"
              disabled={submitting}
              onClick={() => void submitForm(false)}
              className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
            >
              Save as Draft
            </button>
            <button
              type="button"
              disabled={submitting}
              onClick={() => void submitForm(true)}
              className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-60"
            >
              {submitting ? "Submitting..." : "Create & Submit"}
            </button>
          </div>
        </Card>
      </div>
    </AuthenticatedShell>
  );
}
