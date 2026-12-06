export interface PendingHitlItem {
  workflow_run_id: string;
  purchase_request_id: string;
  pr_number: string;
  pr_title: string;
  estimated_budget: string;
  recommended_total: string | null;
  created_at: string;
}

export interface DashboardSummary {
  total_purchase_requests: number;
  active_suppliers: number;
  pending_approvals: number;
  approved_purchase_orders: number;
  total_procurement_expenses: string;
  estimated_savings: string;
  ai_requests: number;
  token_consumption: number;
  estimated_ai_costs_usd: string;
  average_processing_time_ms: number;
  failed_ai_requests: number;
  injection_attempts_blocked: number;
  pr_status_breakdown: Record<string, number>;
  pending_hitl_queue: PendingHitlItem[];
}

export interface AIExecutionLogItem {
  id: string;
  organization_id: string;
  workflow_run_id: string | null;
  trace_id: string;
  agent_name: string;
  provider: string;
  model_name: string;
  fallback_used: boolean;
  prompt_version: string;
  input_tokens: number;
  output_tokens: number;
  estimated_cost_usd: string;
  latency_ms: number;
  status: string;
  error_code: string | null;
  tool_calls_json: Array<Record<string, unknown>>;
  injection_flagged: boolean;
  created_at: string;
}

export interface ObservabilityResponse {
  summary: {
    total_requests: number;
    failed_requests: number;
    fallback_count: number;
    injection_flagged_count: number;
    total_tokens: number;
    total_cost_usd: string;
    avg_latency_ms: number;
  };
  logs: AIExecutionLogItem[];
}
