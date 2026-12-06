import { apiFetch } from "@/lib/api-client";
import type { DashboardSummary, ObservabilityResponse } from "@/types/dashboard-obs";

export async function getDashboardSummary() {
  return apiFetch<DashboardSummary>("/dashboard/summary");
}

export async function getObservabilityLogs(filters: {
  agent_name?: string;
  status?: string;
  injection_flagged?: boolean;
} = {}) {
  const params = new URLSearchParams();
  if (filters.agent_name) params.set("agent_name", filters.agent_name);
  if (filters.status) params.set("status", filters.status);
  if (filters.injection_flagged !== undefined) {
    params.set("injection_flagged", String(filters.injection_flagged));
  }
  return apiFetch<ObservabilityResponse>(`/observability/logs?${params.toString()}`);
}
