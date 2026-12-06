import { apiFetch } from "@/lib/api-client";
import type { PurchaseOrder } from "@/types/hitl-po";

export async function listPurchaseOrders(status = "") {
  const params = new URLSearchParams();
  if (status) params.set("status", status);
  return apiFetch<PurchaseOrder[]>(`/purchase-orders?${params.toString()}`);
}

export async function getPurchaseOrder(poId: string) {
  return apiFetch<PurchaseOrder>(`/purchase-orders/${poId}`);
}
