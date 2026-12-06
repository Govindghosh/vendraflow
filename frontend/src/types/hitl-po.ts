export type POStatus = "issued" | "acknowledged" | "fulfilled" | "cancelled";

export interface POLineItem {
  id: string;
  product_name: string;
  quantity: string;
  unit_price: string;
  tax_rate_percent: string;
  line_total: string;
  tax_amount: string;
}

export interface PurchaseOrder {
  id: string;
  organization_id: string;
  po_number: string;
  purchase_request_id: string;
  workflow_run_id: string | null;
  supplier_id: string;
  approved_quotation_id: string | null;
  hitl_review_id: string | null;
  approved_by: string;
  status: POStatus;
  subtotal: string;
  tax_amount: string;
  shipping_cost: string;
  discount_amount: string;
  grand_total: string;
  currency: string;
  immutable_snapshot: {
    po_number?: string;
    issued_at?: string;
    purchase_request?: {
      id: string;
      pr_number: string;
      title: string;
      department: string;
      estimated_budget: string;
    };
    supplier_snapshot?: {
      id: string;
      name: string;
      code: string;
      contact_name: string;
      contact_email: string;
      payment_terms: string;
      delivery_lead_days: number;
    };
    approved_quotation?: {
      id: string;
      file_name: string;
      file_hash_sha256: string;
      extraction_status: string;
      prompt_injection_detected: boolean;
    };
    pricing_breakdown?: Record<string, unknown>;
    approval_history?: Array<{
      review_id: string;
      reviewer_id: string;
      decision: string;
      comments: string;
      created_at: string;
    }>;
    approved_by?: {
      id: string;
      full_name: string;
      role: string;
    };
    policy_references?: Array<{
      chunk_id?: string;
      document_title?: string;
      section_title?: string;
      page_number?: number;
      excerpt?: string;
    }>;
  };
  issued_at: string;
  line_items: POLineItem[];
  created_at: string;
}

export interface HITLDecisionResponse {
  workflow_status: string;
  review: {
    id: string;
    decision: string;
    comments: string;
    created_at: string;
  };
  purchase_order: PurchaseOrder | null;
}
