import { apiFetch } from "@/lib/api-client";
import type { HITLDecisionResponse } from "@/types/hitl-po";
import type { WorkflowRun, WorkflowRunDetail } from "@/types/workflow";

export async function listWorkflows(filters: {
  purchase_request_id?: string;
  status?: string;
} = {}) {
  const params = new URLSearchParams();
  if (filters.purchase_request_id) params.set("purchase_request_id", filters.purchase_request_id);
  if (filters.status) params.set("status", filters.status);
  return apiFetch<WorkflowRun[]>(`/workflows?${params.toString()}`);
}

export async function getWorkflowDetail(workflowId: string) {
  return apiFetch<WorkflowRunDetail>(`/workflows/${workflowId}`);
}

export async function runWorkflow(payload: {
  purchase_request_id: string;
  execute_sync?: boolean;
  simulate_fail_stage?: string | null;
  weights?: {
    cost: number;
    delivery: number;
    availability: number;
    payment_terms: number;
    performance: number;
  };
}) {
  return apiFetch<WorkflowRunDetail>("/workflows/run", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function resumeWorkflow(workflowId: string) {
  return apiFetch<WorkflowRunDetail>(`/workflows/${workflowId}/resume`, {
    method: "POST",
  });
}

export async function recalculateWorkflowWeights(
  workflowId: string,
  weights: {
    cost: number;
    delivery: number;
    availability: number;
    payment_terms: number;
    performance: number;
  }
) {
  return apiFetch<WorkflowRunDetail>(`/workflows/${workflowId}/recalculate`, {
    method: "POST",
    body: JSON.stringify(weights),
  });
}

export async function submitHitlDecision(
  workflowId: string,
  payload: {
    decision: "approved" | "rejected" | "corrected";
    selected_quotation_id?: string;
    comments: string;
    approve_after_correction?: boolean;
    corrections?: {
      delivery_lead_days?: number;
      payment_terms?: string;
      line_updates?: Array<{
        product_name?: string;
        unit_price?: number;
        tax_rate_percent?: number;
      }>;
    };
  }
) {
  return apiFetch<HITLDecisionResponse>(`/workflows/${workflowId}/hitl-decision`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
