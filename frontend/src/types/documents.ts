export interface PRSupportingAttachment {
  id: string;
  purchase_request_id: string;
  file_name: string;
  file_type: string;
  file_hash_sha256: string;
  extracted_summary: string;
  char_count: number;
  created_at: string;
}

export interface QuotationLineItem {
  id: string;
  product_name: string;
  quantity: string;
  unit_price: string;
  tax_rate_percent: string;
  line_total: string;
  tax_amount: string;
  availability_status: string;
}

export interface SupplierQuotation {
  id: string;
  organization_id: string;
  purchase_request_id: string;
  supplier_id: string;
  uploaded_by: string;
  file_name: string;
  file_type: string;
  file_hash_sha256: string;
  raw_text_length: number;
  extraction_status: "pending" | "extracted" | "failed" | "corrected";
  extracted_payload: {
    supplier_reference?: string;
    currency?: string;
    shipping_cost?: string;
    discount_amount?: string;
    delivery_lead_days?: number | null;
    payment_terms?: string | null;
    warranty_terms?: string | null;
    contractual_conditions?: string[];
  };
  deterministic_totals: {
    currency?: string;
    subtotal?: string;
    total_tax?: string;
    shipping_cost?: string;
    discount_amount?: string;
    grand_total?: string;
    variance_vs_budget?: string | null;
    estimated_savings?: string | null;
    within_budget?: boolean | null;
  };
  prompt_injection_detected: boolean;
  security_warnings: string[];
  missing_fields: string[];
  line_items: QuotationLineItem[];
  created_at: string;
}

export type KnowledgeDocType = "policy" | "contract" | "guideline";

export interface KnowledgeDocument {
  id: string;
  organization_id: string;
  title: string;
  doc_type: KnowledgeDocType;
  file_name: string;
  file_type: string;
  chunk_count: number;
  status: string;
  created_at: string;
}

export interface PolicyCitation {
  chunk_id: string;
  document_id: string;
  document_title: string;
  doc_type: string;
  section_title: string;
  page_number: number;
  excerpt: string;
  rrf_score: number;
}

export interface KnowledgeQueryResponse {
  query: string;
  answer: string;
  has_supporting_policy: boolean;
  citations: PolicyCitation[];
}
