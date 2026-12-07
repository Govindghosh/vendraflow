import { apiFetch } from "@/lib/api-client";
import { DEFAULT_PAGE_SIZES } from "@/lib/constants";
import type {
  PRPriority,
  PRStatus,
  PRSupportingDoc,
  PurchaseRequest,
  PurchaseRequestDetail,
} from "@/types/purchase-request";

export async function listPurchaseRequests(filters: {
  status?: PRStatus | "";
  priority?: PRPriority | "";
  q?: string;
  page?: number;
  page_size?: number;
} = {}) {
  const params = new URLSearchParams();
  if (filters.status) params.set("status", filters.status);
  if (filters.priority) params.set("priority", filters.priority);
  if (filters.q) params.set("q", filters.q);
  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? DEFAULT_PAGE_SIZES.PURCHASE_REQUESTS));
  return apiFetch<PurchaseRequest[]>(`/purchase-requests?${params.toString()}`);
}

export async function getPurchaseRequestDetail(prId: string) {
  return apiFetch<PurchaseRequestDetail>(`/purchase-requests/${prId}`);
}

export async function createPurchaseRequest(payload: {
  title: string;
  department: string;
  priority: PRPriority;
  estimated_budget: number;
  currency: string;
  expected_delivery_date: string;
  justification: string;
  supporting_notes: string;
  supporting_docs: PRSupportingDoc[];
  line_items: {
    item_name: string;
    sku_or_spec: string;
    quantity: number;
    unit: string;
    target_unit_price: number;
  }[];
  submit_immediately: boolean;
}) {
  return apiFetch<PurchaseRequestDetail>("/purchase-requests", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function transitionPR(
  prId: string,
  action: "submit" | "review" | "approve" | "reject",
  comment = ""
) {
  return apiFetch<PurchaseRequestDetail>(`/purchase-requests/${prId}/${action}`, {
    method: "POST",
    body: JSON.stringify({ comment }),
  });
}
