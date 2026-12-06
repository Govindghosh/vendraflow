"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  CheckCircle2,
  GitBranch,
  RotateCcw,
  ShieldAlert,
  Sliders,
  XCircle,
} from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import {
  getWorkflowDetail,
  recalculateWorkflowWeights,
  resumeWorkflow,
  submitHitlDecision,
} from "@/lib/api/workflows";
import { useAuth } from "@/lib/auth-context";
import type { WorkflowRunDetail } from "@/types/workflow";

export default function WorkflowInspectorPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { user } = useAuth();

  const [run, setRun] = useState<WorkflowRunDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const [weights, setWeights] = useState({
    cost: 35,
    delivery: 20,
    availability: 15,
    payment_terms: 15,
    performance: 15,
  });

  const [selectedQuotationId, setSelectedQuotationId] = useState("");
  const [comments, setComments] = useState("");
  const [editLeadDays, setEditLeadDays] = useState("");
  const [editPaymentTerms, setEditPaymentTerms] = useState("");
  const [editUnitPrice, setEditUnitPrice] = useState("");
  const [expandedStep, setExpandedStep] = useState<string | null>(null);

  const loadRun = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getWorkflowDetail(params.id);
      setRun(res.data);
      const wc = res.data.weights_config ?? {};
      if (wc.cost !== undefined) {
        setWeights({
          cost: Number(wc.cost ?? 35),
          delivery: Number(wc.delivery ?? 20),
          availability: Number(wc.availability ?? 15),
          payment_terms: Number(wc.payment_terms ?? 15),
          performance: Number(wc.performance ?? 15),
        });
      }
      const recId = res.data.final_recommendation_json?.recommended_quotation_id;
      if (recId) {
        setSelectedQuotationId(recId);
      }
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load workflow.");
    } finally {
      setLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    if (params.id) {
      void loadRun();
    }
  }, [params.id, loadRun]);

  async function handleResume() {
    if (!run) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const res = await resumeWorkflow(run.id);
      setRun(res.data);
      setNotice("Resumed workflow strictly from failed stage without repeating completed steps.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Resume failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleRecalculate() {
    if (!run) return;
    setBusy(true);
    setError(null);
    try {
      const res = await recalculateWorkflowWeights(run.id, weights);
      setRun(res.data);
      const recId = res.data.final_recommendation_json?.recommended_quotation_id;
      if (recId) setSelectedQuotationId(recId);
      setNotice("Deterministic supplier ranking recalculated using updated weights.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Weight recalculation failed.");
    } finally {
      setBusy(false);
    }
  }

  async function handleHitl(decision: "approved" | "rejected" | "corrected", approveAfter = false) {
    if (!run) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      const hasCorrections =
        Boolean(editLeadDays) || Boolean(editPaymentTerms) || Boolean(editUnitPrice);
      const res = await submitHitlDecision(run.id, {
        decision,
        selected_quotation_id: selectedQuotationId || undefined,
        comments,
        approve_after_correction: approveAfter,
        corrections: hasCorrections
          ? {
              delivery_lead_days: editLeadDays ? Number(editLeadDays) : undefined,
              payment_terms: editPaymentTerms || undefined,
              line_updates: editUnitPrice ? [{ unit_price: Number(editUnitPrice) }] : [],
            }
          : undefined,
      });

      if (res.data.purchase_order) {
        router.push(`/purchase-orders/${res.data.purchase_order.id}`);
        return;
      }
      setNotice(`HITL decision '${res.data.review.decision}' recorded.`);
      await loadRun();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "HITL submission failed.");
    } finally {
      setBusy(false);
    }
  }

  const ranked = run?.final_recommendation_json?.ranked_quotations ?? [];
  const hasInjection = ranked.some((q) => q.prompt_injection_detected);
  const canCorrect =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "procurement_manager" ||
    user?.role === "approver";
  const canApproveOrReject =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "approver";

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link
            href="/workflows"
            className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
          >
            <ArrowLeft className="h-4 w-4" />
            Back to AI Workflows
          </Link>
          {run ? (
            <Link
              href={`/purchase-requests/${run.purchase_request_id}`}
              className="text-xs font-medium text-teal-700 hover:underline"
            >
              Open Linked Purchase Request -&gt;
            </Link>
          ) : null}
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadRun()} /> : null}
        {notice ? (
          <div className="rounded-md border border-teal-200 bg-teal-50 px-4 py-2.5 text-sm text-teal-800">
            {notice}
          </div>
        ) : null}

        {loading || !run ? (
          <TableSkeleton rows={6} />
        ) : (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2.5">
                  <GitBranch className="h-5 w-5 text-teal-700" />
                  <h1 className="text-xl font-semibold text-slate-900">
                    Workflow Run {run.thread_id}
                  </h1>
                  <StatusBadge
                    label={run.status}
                    tone={
                      run.status === "completed"
                        ? "success"
                        : run.status === "failed" || run.status === "rejected"
                        ? "danger"
                        : run.status === "paused_hitl"
                        ? "warning"
                        : "info"
                    }
                  />
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Current Stage: {run.current_stage} | Started:{" "}
                  {run.started_at ? new Date(run.started_at).toLocaleString() : "-"}
                </p>
              </div>

              {run.status === "failed" ? (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() => void handleResume()}
                  className="inline-flex items-center gap-2 rounded-md bg-amber-600 px-4 py-2 text-sm font-medium text-white hover:bg-amber-700 disabled:opacity-60"
                >
                  <RotateCcw className="h-4 w-4" />
                  Resume Failed Stage
                </button>
              ) : null}
            </div>

            {hasInjection ? (
              <div className="flex items-start gap-2.5 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
                <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-red-700" />
                <div>
                  <div className="font-semibold">
                    Prompt Injection Quarantined in Candidate Quotation
                  </div>
                  <p className="mt-0.5 text-xs">
                    One or more quotations embedded instruction-override text. Rankings below are
                    100% deterministic from validated prices, lead times, and verified org policies.
                  </p>
                </div>
              </div>
            ) : null}

            <Card className="p-5">
              <h2 className="text-sm font-semibold text-slate-900">
                LangGraph Stage Pipeline & Execution Telemetry
              </h2>
              <div className="mt-3 space-y-2">
                {run.steps.map((step) => (
                  <div
                    key={step.id}
                    className="rounded-md border border-slate-200 bg-slate-50 p-3 text-xs"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-semibold text-slate-700">
                          Stage {step.stage_order}: {step.stage_name}
                        </span>
                        <StatusBadge
                          label={step.status}
                          tone={
                            step.status === "completed"
                              ? "success"
                              : step.status === "failed"
                              ? "danger"
                              : step.status === "running"
                              ? "warning"
                              : "neutral"
                          }
                        />
                        {(step.stage_name === "policy_verification" ||
                          step.stage_name === "supplier_comparison") && (
                          <StatusBadge label="Parallel Branch" tone="info" />
                        )}
                      </div>
                      <div className="flex items-center gap-3 text-slate-500 tabular-nums">
                        <span>Attempts: {step.attempt_count}</span>
                        <button
                          type="button"
                          onClick={() =>
                            setExpandedStep((prev) => (prev === step.id ? null : step.id))
                          }
                          className="font-medium text-teal-700 hover:underline"
                        >
                          {expandedStep === step.id ? "Hide JSON" : "Inspect Output"}
                        </button>
                      </div>
                    </div>
                    {step.error_message ? (
                      <div className="mt-2 rounded bg-red-100 px-2.5 py-1.5 text-red-800">
                        Error: {step.error_message}
                      </div>
                    ) : null}
                    {expandedStep === step.id ? (
                      <pre className="mt-2 max-h-52 overflow-auto rounded border border-slate-200 bg-white p-2.5 text-[11px] text-slate-700">
                        {JSON.stringify(step.output_json, null, 2)}
                      </pre>
                    ) : null}
                  </div>
                ))}
              </div>
            </Card>

            {ranked.length > 0 ? (
              <div className="grid gap-6 lg:grid-cols-12">
                <Card className="p-5 lg:col-span-8">
                  <h2 className="text-sm font-semibold text-slate-900">
                    Deterministic Supplier Comparison & Explainable Recommendation
                  </h2>
                  <p className="mt-1 text-xs text-slate-600">
                    {run.final_recommendation_json?.rationale}
                  </p>

                  <div className="mt-4 overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="border-b border-slate-200 bg-slate-50 uppercase text-slate-500">
                        <tr>
                          <th className="px-3 py-2">Rank</th>
                          <th className="px-3 py-2">Supplier</th>
                          <th className="px-3 py-2 text-right">Grand Total</th>
                          <th className="px-3 py-2 text-right">Lead</th>
                          <th className="px-3 py-2">Terms</th>
                          <th className="px-3 py-2 text-right">Score</th>
                          <th className="px-3 py-2">Flags</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {ranked.map((r) => (
                          <tr
                            key={r.quotation_id}
                            className={r.rank === 1 ? "bg-teal-50/40" : ""}
                          >
                            <td className="px-3 py-2 font-semibold tabular-nums">#{r.rank}</td>
                            <td className="px-3 py-2 font-medium text-slate-900">
                              {r.supplier_name}
                            </td>
                            <td className="px-3 py-2 text-right tabular-nums font-medium">
                              ${r.grand_total}
                            </td>
                            <td className="px-3 py-2 text-right tabular-nums">
                              {r.delivery_lead_days}d
                            </td>
                            <td className="px-3 py-2">{r.payment_terms}</td>
                            <td className="px-3 py-2 text-right tabular-nums font-semibold text-teal-800">
                              {r.weighted_score}
                            </td>
                            <td className="px-3 py-2">
                              {r.prompt_injection_detected ? (
                                <StatusBadge label="Injection Flagged" tone="danger" />
                              ) : (
                                <StatusBadge label="Clean" tone="success" />
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Card>

                <Card className="p-5 lg:col-span-4">
                  <div className="flex items-center gap-2">
                    <Sliders className="h-4 w-4 text-teal-700" />
                    <h2 className="text-sm font-semibold text-slate-900">
                      Scoring Weight Sliders
                    </h2>
                  </div>
                  <p className="mt-1 text-xs text-slate-500">
                    Adjust criteria weights and recompute scores deterministically.
                  </p>
                  <div className="mt-4 space-y-3 text-xs">
                    {(
                      [
                        ["cost", "Total Cost"],
                        ["delivery", "Delivery Timeline"],
                        ["availability", "Availability"],
                        ["payment_terms", "Payment Terms"],
                        ["performance", "Supplier Rating"],
                      ] as const
                    ).map(([key, label]) => (
                      <div key={key}>
                        <div className="flex justify-between font-medium text-slate-700">
                          <span>{label}</span>
                          <span className="tabular-nums">{weights[key]}%</span>
                        </div>
                        <input
                          type="range"
                          min={0}
                          max={100}
                          value={weights[key]}
                          onChange={(e) =>
                            setWeights((prev) => ({ ...prev, [key]: Number(e.target.value) }))
                          }
                          className="w-full accent-teal-700"
                        />
                      </div>
                    ))}
                    <button
                      type="button"
                      disabled={busy}
                      onClick={() => void handleRecalculate()}
                      className="w-full rounded-md border border-teal-700 bg-teal-50 px-3 py-1.5 font-medium text-teal-800 hover:bg-teal-100 disabled:opacity-50"
                    >
                      Recalculate Deterministic Scores
                    </button>
                  </div>
                </Card>
              </div>
            ) : null}

            {run.final_recommendation_json?.policy_summary ? (
              <Card className="p-5">
                <div className="flex items-center justify-between">
                  <h2 className="text-sm font-semibold text-slate-900">
                    Policy Verification & Source Citations
                  </h2>
                  <StatusBadge
                    label={run.final_recommendation_json.policy_compliance ?? "checked"}
                    tone={
                      run.final_recommendation_json.policy_compliance === "compliant"
                        ? "success"
                        : "warning"
                    }
                  />
                </div>
                <p className="mt-2 text-sm text-slate-700">
                  {run.final_recommendation_json.policy_summary}
                </p>
                {(run.final_recommendation_json.policy_citations ?? []).length > 0 ? (
                  <div className="mt-3 grid gap-2 sm:grid-cols-2">
                    {(run.final_recommendation_json.policy_citations ?? []).map((cit) => (
                      <div
                        key={cit.chunk_id}
                        className="rounded border border-slate-200 bg-slate-50 p-2.5 text-xs"
                      >
                        <div className="font-semibold text-teal-800">
                          {cit.document_title} | {cit.section_title} (p.{cit.page_number})
                        </div>
                        <p className="mt-1 text-slate-600">{cit.excerpt}</p>
                      </div>
                    ))}
                  </div>
                ) : null}
              </Card>
            ) : null}

            {run.status === "paused_hitl" && canCorrect ? (
              <Card className="border-teal-200 p-5">
                <h2 className="text-base font-semibold text-slate-900">
                  Human-in-the-Loop (HITL) Approval & Field Correction Gate
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Optional: correct extracted quotation values (triggering deterministic math
                  recalculation) before issuing an immutable Purchase Order.
                </p>

                <div className="mt-4 grid gap-3 sm:grid-cols-4">
                  <div className="sm:col-span-2">
                    <label className="text-xs font-medium text-slate-600">
                      Selected Supplier Quotation
                    </label>
                    <select
                      value={selectedQuotationId}
                      onChange={(e) => setSelectedQuotationId(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    >
                      {ranked.map((r) => (
                        <option key={r.quotation_id} value={r.quotation_id}>
                          #{r.rank} {r.supplier_name} (${r.grand_total})
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-600">
                      Override Line Unit Price ($)
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      placeholder="Optional"
                      value={editUnitPrice}
                      onChange={(e) => setEditUnitPrice(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm tabular-nums"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-600">
                      Override Lead Days
                    </label>
                    <input
                      type="number"
                      placeholder="Optional"
                      value={editLeadDays}
                      onChange={(e) => setEditLeadDays(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm tabular-nums"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="text-xs font-medium text-slate-600">
                      Override Payment Terms
                    </label>
                    <input
                      placeholder="e.g. Net 30 (optional)"
                      value={editPaymentTerms}
                      onChange={(e) => setEditPaymentTerms(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    />
                  </div>
                  <div className="sm:col-span-2">
                    <label className="text-xs font-medium text-slate-600">Reviewer Comments</label>
                    <input
                      placeholder="Audit comment for approval / correction / rejection"
                      value={comments}
                      onChange={(e) => setComments(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    />
                  </div>
                </div>

                <div className="mt-4 flex flex-wrap gap-3">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void handleHitl("corrected", false)}
                    className="rounded-md border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
                  >
                    Save Corrections & Recalculate
                  </button>
                  {canApproveOrReject ? (
                    <>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() =>
                          void handleHitl(
                            editLeadDays || editPaymentTerms || editUnitPrice
                              ? "corrected"
                              : "approved",
                            true
                          )
                        }
                        className="inline-flex items-center gap-1.5 rounded-md bg-green-700 px-4 py-2 text-xs font-medium text-white hover:bg-green-800 disabled:opacity-60"
                      >
                        <CheckCircle2 className="h-4 w-4" />
                        Approve & Issue Immutable PO
                      </button>
                      <button
                        type="button"
                        disabled={busy}
                        onClick={() => void handleHitl("rejected", false)}
                        className="inline-flex items-center gap-1.5 rounded-md border border-red-300 bg-white px-4 py-2 text-xs font-medium text-red-700 hover:bg-red-50 disabled:opacity-60"
                      >
                        <XCircle className="h-4 w-4" />
                        Reject Recommendation
                      </button>
                    </>
                  ) : (
                    <StatusBadge
                      label="Approver or Admin role required for final PO approval"
                      tone="warning"
                    />
                  )}
                </div>
              </Card>
            ) : null}
          </>
        )}
      </div>
    </AuthenticatedShell>
  );
}
