"use client";

import React, { useState } from "react";
import { X } from "lucide-react";

import { ErrorBanner } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import { createSupplier, updateSupplier } from "@/lib/api/suppliers";
import type { RiskLevel, Supplier } from "@/types/supplier";

export function SupplierFormModal({
  initial,
  onClose,
  onSaved,
}: {
  initial?: Supplier | null;
  onClose: () => void;
  onSaved: () => void;
}) {
  const [name, setName] = useState(initial?.name ?? "");
  const [code, setCode] = useState(initial?.code ?? "");
  const [contactName, setContactName] = useState(initial?.contact_name ?? "");
  const [contactEmail, setContactEmail] = useState(initial?.contact_email ?? "");
  const [contactPhone, setContactPhone] = useState(initial?.contact_phone ?? "");
  const [categoriesText, setCategoriesText] = useState(
    (initial?.categories ?? []).join(", ")
  );
  const [paymentTerms, setPaymentTerms] = useState(initial?.payment_terms ?? "Net 30");
  const [leadDays, setLeadDays] = useState(String(initial?.default_lead_time_days ?? 14));
  const [deliveryScore, setDeliveryScore] = useState(
    String(initial?.delivery_performance_score ?? "92.00")
  );
  const [rating, setRating] = useState(String(initial?.quality_rating ?? "4.40"));
  const [riskLevel, setRiskLevel] = useState<RiskLevel>(initial?.risk_level ?? "low");
  const [notes, setNotes] = useState(initial?.notes ?? "");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    const categories = categoriesText
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    try {
      if (initial) {
        await updateSupplier(initial.id, {
          name,
          contact_name: contactName,
          contact_email: contactEmail,
          contact_phone: contactPhone,
          categories,
          payment_terms: paymentTerms,
          default_lead_time_days: Number(leadDays),
          delivery_performance_score: Number(deliveryScore),
          quality_rating: Number(rating),
          risk_level: riskLevel,
          notes,
        });
      } else {
        await createSupplier({
          name,
          code,
          contact_name: contactName,
          contact_email: contactEmail,
          contact_phone: contactPhone,
          categories,
          supplied_products: [],
          payment_terms: paymentTerms,
          default_lead_time_days: Number(leadDays),
          delivery_performance_score: Number(deliveryScore),
          quality_rating: Number(rating),
          risk_level: riskLevel,
          notes,
        });
      }
      onSaved();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to save supplier.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
      <div className="w-full max-w-xl rounded-lg border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-200 pb-3">
          <h2 className="text-base font-semibold text-slate-900">
            {initial ? `Edit Supplier (${initial.code})` : "Register New Supplier"}
          </h2>
          <button
            type="button"
            onClick={onClose}
            className="rounded p-1 text-slate-500 hover:bg-slate-100"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {error ? (
          <div className="mt-3">
            <ErrorBanner message={error} />
          </div>
        ) : null}

        <form onSubmit={handleSubmit} className="mt-4 grid gap-3 sm:grid-cols-2">
          <div>
            <label className="text-xs font-medium text-slate-600">Supplier Name</label>
            <input
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Code</label>
            <input
              required
              disabled={Boolean(initial)}
              value={code}
              onChange={(e) => setCode(e.target.value)}
              placeholder="SUP-001"
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm disabled:bg-slate-100"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Contact Name</label>
            <input
              required
              value={contactName}
              onChange={(e) => setContactName(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Contact Email</label>
            <input
              required
              type="email"
              value={contactEmail}
              onChange={(e) => setContactEmail(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Phone</label>
            <input
              value={contactPhone}
              onChange={(e) => setContactPhone(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Payment Terms</label>
            <select
              value={paymentTerms}
              onChange={(e) => setPaymentTerms(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="Net 30">Net 30</option>
              <option value="Net 45">Net 45</option>
              <option value="Net 60">Net 60</option>
              <option value="Net 15">Net 15</option>
              <option value="50% Advance">50% Advance</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Lead Time (Days)</label>
            <input
              type="number"
              min={1}
              max={365}
              value={leadDays}
              onChange={(e) => setLeadDays(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Risk Level</label>
            <select
              value={riskLevel}
              onChange={(e) => setRiskLevel(e.target.value as RiskLevel)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Delivery Score (%)</label>
            <input
              type="number"
              step="0.01"
              min={0}
              max={100}
              value={deliveryScore}
              onChange={(e) => setDeliveryScore(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div>
            <label className="text-xs font-medium text-slate-600">Quality Rating (0-5)</label>
            <input
              type="number"
              step="0.01"
              min={0}
              max={5}
              value={rating}
              onChange={(e) => setRating(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="text-xs font-medium text-slate-600">
              Categories (comma separated)
            </label>
            <input
              value={categoriesText}
              onChange={(e) => setCategoriesText(e.target.value)}
              placeholder="CNC Tooling, Raw Metals"
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>
          <div className="sm:col-span-2">
            <label className="text-xs font-medium text-slate-600">Notes</label>
            <textarea
              rows={2}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2 sm:col-span-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving}
              className="rounded-md bg-teal-700 px-4 py-1.5 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-60"
            >
              {saving ? "Saving..." : initial ? "Save Changes" : "Create Supplier"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
