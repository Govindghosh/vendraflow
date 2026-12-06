import { apiFetch } from "@/lib/api-client";
import type {
  KnowledgeDocType,
  KnowledgeDocument,
  KnowledgeQueryResponse,
  PRSupportingAttachment,
  SupplierQuotation,
} from "@/types/documents";

export async function listPRSupportingDocs(prId: string) {
  return apiFetch<PRSupportingAttachment[]>(`/purchase-requests/${prId}/supporting-docs`);
}

export async function uploadPRSupportingDoc(prId: string, file: File) {
  const form = new FormData();
  form.append("file", file);
  return apiFetch<PRSupportingAttachment>(`/purchase-requests/${prId}/supporting-docs`, {
    method: "POST",
    body: form,
  });
}

export async function listPRQuotations(prId: string) {
  return apiFetch<SupplierQuotation[]>(`/purchase-requests/${prId}/quotations`);
}

export async function uploadPRQuotation(prId: string, supplierId: string, file: File) {
  const form = new FormData();
  form.append("supplier_id", supplierId);
  form.append("file", file);
  return apiFetch<SupplierQuotation>(`/purchase-requests/${prId}/quotations`, {
    method: "POST",
    body: form,
  });
}

export async function listKnowledgeDocs() {
  return apiFetch<KnowledgeDocument[]>("/knowledge-base/documents");
}

export async function uploadKnowledgeDoc(
  title: string,
  docType: KnowledgeDocType,
  file: File
) {
  const form = new FormData();
  form.append("title", title);
  form.append("doc_type", docType);
  form.append("file", file);
  return apiFetch<KnowledgeDocument>("/knowledge-base/documents", {
    method: "POST",
    body: form,
  });
}

export async function deleteKnowledgeDoc(docId: string) {
  return apiFetch<{ deleted: boolean }>(`/knowledge-base/documents/${docId}`, {
    method: "DELETE",
  });
}

export async function queryKnowledgeBase(query: string, topK = 5) {
  return apiFetch<KnowledgeQueryResponse>("/knowledge-base/query", {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}
