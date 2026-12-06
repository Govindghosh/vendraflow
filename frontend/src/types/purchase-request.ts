export type PRStatus =
  | "draft"
  | "submitted"
  | "under_review"
  | "ai_processing"
  | "awaiting_hitl"
  | "approved"
  | "rejected"
  | "po_issued";

export type PRPriority = "low" | "medium" | "high" | "critical";

export interface PRLineItem {
  id: string;
  item_name: string;
  sku_or_spec: string;
  quantity: string;
  unit: string;
  target_unit_price: string;
}

export interface PRStatusHistoryItem {
  id: string;
  from_status: string | null;
  to_status: string;
  changed_by: string;
  comment: string;
  created_at: string;
}

export interface PRSupportingDoc {
  name: string;
  reference_note: string;
}

export interface PurchaseRequest {
  id: string;
  organization_id: string;
  pr_number: string;
  requester_id: string;
  title: string;
  department: string;
  priority: PRPriority;
  estimated_budget: string;
  currency: string;
  expected_delivery_date: string;
  justification: string;
  supporting_notes: string;
  supporting_docs: PRSupportingDoc[];
  status: PRStatus;
  reviewer_id: string | null;
  rejection_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface PurchaseRequestDetail extends PurchaseRequest {
  line_items: PRLineItem[];
  status_history: PRStatusHistoryItem[];
}
