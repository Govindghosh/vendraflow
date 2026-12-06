export type RiskLevel = "low" | "medium" | "high";

export interface SuppliedProductItem {
  name: string;
  sku: string;
  unit_price_hint?: number | string | null;
}

export interface Supplier {
  id: string;
  organization_id: string;
  name: string;
  code: string;
  contact_name: string;
  contact_email: string;
  contact_phone: string;
  categories: string[];
  supplied_products: SuppliedProductItem[];
  payment_terms: string;
  default_lead_time_days: number;
  delivery_performance_score: string;
  quality_rating: string;
  risk_level: RiskLevel;
  is_active: boolean;
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface SupplierHistorySummary {
  total_quotations: number;
  total_purchase_orders: number;
  total_spend: string;
  recent_quotations: Record<string, unknown>[];
  recent_purchase_orders: Record<string, unknown>[];
}

export interface SupplierDetail {
  supplier: Supplier;
  history: SupplierHistorySummary;
}

export interface SupplierCompareItem {
  supplier: Supplier;
  composite_profile_score: string;
  rank: number;
}

export interface SupplierCompareResponse {
  items: SupplierCompareItem[];
  best_overall_supplier_id: string;
}
