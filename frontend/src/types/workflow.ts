export type WorkflowRunStatus =
  | "pending"
  | "running"
  | "paused_hitl"
  | "completed"
  | "failed"
  | "rejected";

export type WorkflowStepStatus =
  | "pending"
  | "running"
  | "completed"
  | "failed"
  | "skipped";

export interface WorkflowStep {
  id: string;
  stage_name: string;
  stage_order: number;
  status: WorkflowStepStatus;
  attempt_count: number;
  input_summary_json: Record<string, unknown>;
  output_json: Record<string, unknown>;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface RankedQuotationScore {
  quotation_id: string;
  supplier_id: string;
  supplier_name: string;
  file_name: string;
  grand_total: string;
  subtotal: string;
  total_tax: string;
  delivery_lead_days: number;
  payment_terms: string;
  weighted_score: string;
  rank: number;
  prompt_injection_detected: boolean;
  criteria_scores: {
    cost: string;
    delivery: string;
    availability: string;
    payment_terms: string;
    performance: string;
  };
}

export interface WorkflowRun {
  id: string;
  organization_id: string;
  purchase_request_id: string;
  thread_id: string;
  initiated_by: string;
  status: WorkflowRunStatus;
  current_stage: string;
  weights_config: Record<string, string | number>;
  final_recommendation_json: {
    recommended_quotation_id?: string;
    recommended_supplier_id?: string;
    rationale?: string;
    tradeoffs?: string[];
    ranked_quotations?: RankedQuotationScore[];
    policy_compliance?: string;
    policy_summary?: string;
    policy_findings?: string[];
    policy_citations?: Array<{
      chunk_id: string;
      document_title: string;
      section_title: string;
      page_number: number;
      excerpt: string;
    }>;
  };
  draft_po_payload: Record<string, unknown>;
  error_message: string | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface WorkflowRunDetail extends WorkflowRun {
  steps: WorkflowStep[];
}
