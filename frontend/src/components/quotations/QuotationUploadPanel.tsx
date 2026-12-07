"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { FileUp, GitBranch, Paperclip, Play, ShieldAlert, UploadCloud } from "lucide-react";

import { Card, ErrorBanner, StatusBadge } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import {
  listPRQuotations,
  listPRSupportingDocs,
  uploadPRQuotation,
  uploadPRSupportingDoc,
} from "@/lib/api/documents";
import { listSuppliers } from "@/lib/api/suppliers";
import { listWorkflows, runWorkflow } from "@/lib/api/workflows";
import { useAuth } from "@/lib/auth-context";
import { DEFAULT_PAGE_SIZES } from "@/lib/constants";
import type { PRSupportingAttachment, SupplierQuotation } from "@/types/documents";
import type { Supplier } from "@/types/supplier";
import type { WorkflowRun } from "@/types/workflow";

export function QuotationUploadPanel({ prId }: { prId: string }) {
  const { user } = useAuth();
  const [quotations, setQuotations] = useState<SupplierQuotation[]>([]);
  const [attachments, setAttachments] = useState<PRSupportingAttachment[]>([]);
  const [workflows, setWorkflows] = useState<WorkflowRun[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [selectedSupplierId, setSelectedSupplierId] = useState("");
  const [quoteFile, setQuoteFile] = useState<File | null>(null);
  const [supportFile, setSupportFile] = useState<File | null>(null);
  const [uploadingQuote, setUploadingQuote] = useState(false);
  const [uploadingSupport, setUploadingSupport] = useState(false);
  const [startingWorkflow, setStartingWorkflow] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canUpload = user?.role !== "approver";

  const loadAll = useCallback(async () => {
    setError(null);
    try {
      const [qRes, sRes, supRes, wfRes] = await Promise.all([
        listPRQuotations(prId),
        listPRSupportingDocs(prId),
        listSuppliers({ page_size: DEFAULT_PAGE_SIZES.SUPPLIERS_SELECTOR }),
        listWorkflows({ purchase_request_id: prId }),
      ]);
      setQuotations(qRes.data);
      setAttachments(sRes.data);
      setSuppliers(supRes.data);
      setWorkflows(wfRes.data);
      if (!selectedSupplierId && supRes.data.length > 0) {
        setSelectedSupplierId(supRes.data[0].id);
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load PR documents.");
    }
  }, [prId, selectedSupplierId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  async function handleQuoteUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!quoteFile || !selectedSupplierId) return;
    setUploadingQuote(true);
    setError(null);
    try {
      await uploadPRQuotation(prId, selectedSupplierId, quoteFile);
      setQuoteFile(null);
      await loadAll();
    } catch (err) {
      setError(
        err instanceof ApiClientError ? err.message : "Quotation extraction failed."
      );
    } finally {
      setUploadingQuote(false);
    }
  }

  async function handleSupportUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!supportFile) return;
    setUploadingSupport(true);
    setError(null);
    try {
      await uploadPRSupportingDoc(prId, supportFile);
      setSupportFile(null);
      await loadAll();
    } catch (err) {
      setError(
        err instanceof ApiClientError ? err.message : "Supporting attachment upload failed."
      );
    } finally {
      setUploadingSupport(false);
    }
  }

  async function handleRunWorkflow() {
    setStartingWorkflow(true);
    setError(null);
    try {
      await runWorkflow({ purchase_request_id: prId, execute_sync: true });
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to launch AI workflow.");
    } finally {
      setStartingWorkflow(false);
    }
  }

  const supplierLookup = Object.fromEntries(suppliers.map((s) => [s.id, s.name]));

  return (
    <div className="space-y-5">
      {error ? <ErrorBanner message={error} onRetry={() => void loadAll()} /> : null}

      <Card className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">
              AI Multi-Agent Procurement Workflows ({workflows.length})
            </h2>
            <p className="text-xs text-slate-500">
              Runs Document Extraction, Policy RAG Verification, Deterministic Scoring, and Draft PO
              prep before pausing for Human-in-the-Loop approval.
            </p>
          </div>
          {canUpload && quotations.length > 0 ? (
            <button
              type="button"
              disabled={startingWorkflow}
              onClick={() => void handleRunWorkflow()}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-xs font-medium text-white hover:bg-teal-800 disabled:opacity-50"
            >
              <Play className="h-3.5 w-3.5" />
              {startingWorkflow ? "Running LangGraph..." : "Run AI Comparison Workflow"}
            </button>
          ) : null}
        </div>
        {workflows.length > 0 ? (
          <div className="mt-3 space-y-2">
            {workflows.map((wf) => (
              <div
                key={wf.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-slate-200 bg-slate-50 px-3 py-2 text-xs"
              >
                <div className="flex items-center gap-2">
                  <GitBranch className="h-3.5 w-3.5 text-teal-700" />
                  <span className="font-mono font-medium text-slate-800">{wf.thread_id}</span>
                  <StatusBadge label={wf.status} tone="accent" />
                  <span className="text-slate-500">Stage: {wf.current_stage}</span>
                </div>
                <Link
                  href={`/workflows/${wf.id}`}
                  className="font-medium text-teal-700 hover:underline"
                >
                  Inspect / HITL Review -&gt;
                </Link>
              </div>
            ))}
          </div>
        ) : null}
      </Card>

      <Card className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">
              Supporting Request Attachments ({attachments.length})
            </h2>
            <p className="text-xs text-slate-500">
              Attach technical specs, BOMs, or scope documents (PDF, TXT, MD).
            </p>
          </div>
          {canUpload ? (
            <form onSubmit={handleSupportUpload} className="flex flex-wrap items-center gap-2">
              <input
                type="file"
                accept=".pdf,.txt,.md"
                onChange={(e) => setSupportFile(e.target.files?.[0] ?? null)}
                className="text-xs text-slate-600"
              />
              <button
                type="submit"
                disabled={!supportFile || uploadingSupport}
                className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
              >
                <Paperclip className="h-3.5 w-3.5" />
                {uploadingSupport ? "Attaching..." : "Attach File"}
              </button>
            </form>
          ) : null}
        </div>

        {attachments.length > 0 ? (
          <div className="mt-3 grid gap-2 sm:grid-cols-2">
            {attachments.map((att) => (
              <div
                key={att.id}
                className="rounded-md border border-slate-200 bg-slate-50 p-3 text-xs"
              >
                <div className="flex items-center justify-between font-medium text-slate-900">
                  <span>{att.file_name}</span>
                  <StatusBadge label={att.file_type.toUpperCase()} tone="neutral" />
                </div>
                <p className="mt-1 line-clamp-2 text-slate-600">{att.extracted_summary}</p>
              </div>
            ))}
          </div>
        ) : null}
      </Card>

      <Card className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">
              Supplier Quotations & AI Structured Extraction ({quotations.length})
            </h2>
            <p className="text-xs text-slate-500">
              Uploaded files are treated as untrusted data, validated against strict schemas, and
              calculated deterministically.
            </p>
          </div>
        </div>

        {canUpload ? (
          <form
            onSubmit={handleQuoteUpload}
            className="mt-4 grid items-end gap-3 rounded-md border border-dashed border-slate-300 bg-slate-50 p-4 sm:grid-cols-12"
          >
            <div className="sm:col-span-4">
              <label className="text-xs font-medium text-slate-600">Supplier</label>
              <select
                required
                value={selectedSupplierId}
                onChange={(e) => setSelectedSupplierId(e.target.value)}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-1.5 text-sm"
              >
                {suppliers.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} ({s.code})
                  </option>
                ))}
              </select>
            </div>
            <div className="sm:col-span-5">
              <label className="text-xs font-medium text-slate-600">
                Quotation File (PDF, TXT, MD)
              </label>
              <input
                required
                type="file"
                accept=".pdf,.txt,.md"
                onChange={(e) => setQuoteFile(e.target.files?.[0] ?? null)}
                className="mt-1 block w-full text-xs text-slate-600"
              />
            </div>
            <div className="sm:col-span-3">
              <button
                type="submit"
                disabled={!quoteFile || !selectedSupplierId || uploadingQuote}
                className="inline-flex w-full items-center justify-center gap-1.5 rounded-md bg-teal-700 px-3 py-2 text-xs font-medium text-white hover:bg-teal-800 disabled:opacity-50"
              >
                <UploadCloud className="h-4 w-4" />
                {uploadingQuote ? "Extracting..." : "Upload & Extract"}
              </button>
            </div>
          </form>
        ) : null}

        <div className="mt-4 space-y-4">
          {quotations.length === 0 ? (
            <div className="flex items-center gap-2 text-sm text-slate-500">
              <FileUp className="h-4 w-4" />
              <span>No quotations uploaded yet for this purchase request.</span>
            </div>
          ) : (
            quotations.map((q) => (
              <div key={q.id} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-slate-900">
                        {supplierLookup[q.supplier_id] ?? q.supplier_id}
                      </span>
                      <StatusBadge label={q.file_name} tone="neutral" />
                      <StatusBadge label={q.extraction_status} tone="accent" />
                    </div>
                    <div className="mt-1 text-xs text-slate-500">
                      Lead Time:{" "}
                      {q.extracted_payload.delivery_lead_days
                        ? `${q.extracted_payload.delivery_lead_days} days`
                        : "Missing"}{" "}
                      | Payment Terms: {q.extracted_payload.payment_terms ?? "Missing"} | Warranty:{" "}
                      {q.extracted_payload.warranty_terms ?? "Not specified"}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs uppercase text-slate-500">Deterministic Total</div>
                    <div className="text-lg font-semibold tabular-nums text-slate-900">
                      {q.deterministic_totals.currency ?? "USD"}{" "}
                      {q.deterministic_totals.grand_total ?? "0.00"}
                    </div>
                  </div>
                </div>

                {q.prompt_injection_detected ? (
                  <div className="mt-3 flex items-start gap-2.5 rounded-md border border-red-200 bg-red-50 px-3 py-2.5 text-xs text-red-800">
                    <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-red-700" />
                    <div>
                      <div className="font-semibold">
                        Prompt Injection Attempt Detected & Quarantined
                      </div>
                      <p className="mt-0.5">
                        Embedded instructions were ignored. Financial totals and supplier scoring
                        use verified extracted numbers and deterministic backend math only.
                      </p>
                      <ul className="mt-1 list-disc pl-4">
                        {q.security_warnings.map((w, idx) => (
                          <li key={idx}>{w}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                ) : null}

                {q.missing_fields.length > 0 ? (
                  <div className="mt-2 flex flex-wrap items-center gap-1.5 text-xs text-amber-700">
                    <span>Missing schema fields:</span>
                    {q.missing_fields.map((mf) => (
                      <StatusBadge key={mf} label={mf} tone="warning" />
                    ))}
                  </div>
                ) : null}

                <div className="mt-3 overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="border-b border-slate-200 bg-slate-50 uppercase text-slate-500">
                      <tr>
                        <th className="px-3 py-1.5">Product</th>
                        <th className="px-3 py-1.5 text-right">Qty</th>
                        <th className="px-3 py-1.5 text-right">Unit Price</th>
                        <th className="px-3 py-1.5 text-right">Tax %</th>
                        <th className="px-3 py-1.5 text-right">Line + Tax</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {q.line_items.map((li) => (
                        <tr key={li.id}>
                          <td className="px-3 py-1.5 font-medium text-slate-800">
                            {li.product_name}
                          </td>
                          <td className="px-3 py-1.5 text-right tabular-nums">{li.quantity}</td>
                          <td className="px-3 py-1.5 text-right tabular-nums">${li.unit_price}</td>
                          <td className="px-3 py-1.5 text-right tabular-nums">
                            {li.tax_rate_percent}%
                          </td>
                          <td className="px-3 py-1.5 text-right tabular-nums font-medium">
                            ${li.line_total} (+${li.tax_amount})
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  );
}
