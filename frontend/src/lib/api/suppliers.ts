import { apiFetch } from "@/lib/api-client";
import { DEFAULT_PAGE_SIZES } from "@/lib/constants";
import type {
  RiskLevel,
  SuppliedProductItem,
  Supplier,
  SupplierCompareResponse,
  SupplierDetail,
} from "@/types/supplier";

export interface SupplierListFilters {
  q?: string;
  category?: string;
  min_rating?: string;
  payment_terms?: string;
  risk_level?: RiskLevel | "";
  page?: number;
  page_size?: number;
}

export async function listSuppliers(filters: SupplierListFilters = {}) {
  const params = new URLSearchParams();
  if (filters.q) params.set("q", filters.q);
  if (filters.category) params.set("category", filters.category);
  if (filters.min_rating) params.set("min_rating", filters.min_rating);
  if (filters.payment_terms) params.set("payment_terms", filters.payment_terms);
  if (filters.risk_level) params.set("risk_level", filters.risk_level);
  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? DEFAULT_PAGE_SIZES.SUPPLIERS));
  return apiFetch<Supplier[]>(`/suppliers?${params.toString()}`);
}

export async function getSupplierDetail(supplierId: string) {
  return apiFetch<SupplierDetail>(`/suppliers/${supplierId}`);
}

export async function createSupplier(payload: {
  name: string;
  code: string;
  contact_name: string;
  contact_email: string;
  contact_phone: string;
  categories: string[];
  supplied_products: SuppliedProductItem[];
  payment_terms: string;
  default_lead_time_days: number;
  delivery_performance_score: number;
  quality_rating: number;
  risk_level: RiskLevel;
  notes: string;
}) {
  return apiFetch<Supplier>("/suppliers", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function updateSupplier(
  supplierId: string,
  payload: Partial<{
    name: string;
    contact_name: string;
    contact_email: string;
    contact_phone: string;
    categories: string[];
    payment_terms: string;
    default_lead_time_days: number;
    delivery_performance_score: number;
    quality_rating: number;
    risk_level: RiskLevel;
    is_active: boolean;
    notes: string;
  }>
) {
  return apiFetch<Supplier>(`/suppliers/${supplierId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function compareSuppliers(supplierIds: string[]) {
  return apiFetch<SupplierCompareResponse>("/suppliers/compare", {
    method: "POST",
    body: JSON.stringify({ supplier_ids: supplierIds }),
  });
}
