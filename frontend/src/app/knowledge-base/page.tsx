"use client";

import React, { useCallback, useEffect, useState } from "react";
import { BookOpen, FileText, Search, Trash2, UploadCloud } from "lucide-react";

import { AuthenticatedShell } from "@/components/layout/AuthenticatedShell";
import { Card, EmptyState, ErrorBanner, StatusBadge, TableSkeleton } from "@/components/ui";
import { ApiClientError } from "@/lib/api-client";
import {
  deleteKnowledgeDoc,
  listKnowledgeDocs,
  queryKnowledgeBase,
  uploadKnowledgeDoc,
} from "@/lib/api/documents";
import { useAuth } from "@/lib/auth-context";
import type {
  KnowledgeDocType,
  KnowledgeDocument,
  KnowledgeQueryResponse,
} from "@/types/documents";

export default function KnowledgeBasePage() {
  const { user } = useAuth();
  const [docs, setDocs] = useState<KnowledgeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [title, setTitle] = useState("");
  const [docType, setDocType] = useState<KnowledgeDocType>("policy");
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  const [queryText, setQueryText] = useState("");
  const [queryResult, setQueryResult] = useState<KnowledgeQueryResponse | null>(null);
  const [querying, setQuerying] = useState(false);

  const canManage =
    user?.role === "super_admin" ||
    user?.role === "org_admin" ||
    user?.role === "procurement_manager";

  const loadDocs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listKnowledgeDocs();
      setDocs(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Failed to load knowledge base.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user) {
      void loadDocs();
    }
  }, [user, loadDocs]);

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!file || !title.trim()) return;
    setUploading(true);
    setError(null);
    try {
      await uploadKnowledgeDoc(title.trim(), docType, file);
      setTitle("");
      setFile(null);
      await loadDocs();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(docId: string) {
    setError(null);
    try {
      await deleteKnowledgeDoc(docId);
      await loadDocs();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Delete failed.");
    }
  }

  async function handleQuery(e: React.FormEvent) {
    e.preventDefault();
    if (!queryText.trim()) return;
    setQuerying(true);
    setError(null);
    try {
      const res = await queryKnowledgeBase(queryText.trim());
      setQueryResult(res.data);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Policy query failed.");
    } finally {
      setQuerying(false);
    }
  }

  return (
    <AuthenticatedShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            Procurement Knowledge Base & Hybrid RAG
          </h1>
          <p className="text-sm text-slate-500">
            Tenant-isolated policy repository indexed with pgvector embeddings and Postgres
            full-text search for cited verification.
          </p>
        </div>

        {error ? <ErrorBanner message={error} onRetry={() => void loadDocs()} /> : null}

        <div className="grid gap-6 lg:grid-cols-12">
          <div className="space-y-5 lg:col-span-7">
            <Card className="p-5">
              <h2 className="text-sm font-semibold text-slate-900">
                Policy & Guideline Semantic Search (Cited RAG)
              </h2>
              <form onSubmit={handleQuery} className="mt-3 flex gap-2">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                  <input
                    required
                    value={queryText}
                    onChange={(e) => setQueryText(e.target.value)}
                    placeholder="Ask about approval thresholds, Net 30 payment policy, lead times..."
                    className="w-full rounded-md border border-slate-300 py-1.5 pl-9 pr-3 text-sm"
                  />
                </div>
                <button
                  type="submit"
                  disabled={querying}
                  className="rounded-md bg-teal-700 px-4 py-1.5 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-60"
                >
                  {querying ? "Searching..." : "Verify Policy"}
                </button>
              </form>

              {queryResult ? (
                <div className="mt-4 space-y-3 rounded-md border border-slate-200 bg-slate-50 p-4">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                      Grounded Policy Answer
                    </span>
                    <StatusBadge
                      label={
                        queryResult.has_supporting_policy
                          ? `${queryResult.citations.length} Citations`
                          : "No Policy Match"
                      }
                      tone={queryResult.has_supporting_policy ? "success" : "warning"}
                    />
                  </div>
                  <p className="whitespace-pre-line text-sm text-slate-800">
                    {queryResult.answer}
                  </p>

                  {queryResult.citations.length > 0 ? (
                    <div className="space-y-2 border-t border-slate-200 pt-3">
                      <div className="text-xs font-semibold text-slate-600">
                        Verified Source Citations
                      </div>
                      {queryResult.citations.map((cit) => (
                        <div
                          key={cit.chunk_id}
                          className="rounded border border-slate-200 bg-white p-2.5 text-xs"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-1 font-medium text-teal-800">
                            <span>
                              {cit.document_title} | {cit.section_title} (p.{cit.page_number})
                            </span>
                            <span className="tabular-nums text-slate-500">
                              RRF: {cit.rrf_score.toFixed(4)}
                            </span>
                          </div>
                          <p className="mt-1 text-slate-600">{cit.excerpt}</p>
                        </div>
                      ))}
                    </div>
                  ) : null}
                </div>
              ) : null}
            </Card>

            {loading ? (
              <TableSkeleton rows={4} />
            ) : docs.length === 0 ? (
              <EmptyState
                icon={<BookOpen className="h-8 w-8" />}
                title="No knowledge documents indexed"
                description="Upload organizational procurement policies, contracts, or guidelines."
              />
            ) : (
              <Card className="overflow-hidden">
                <div className="border-b border-slate-200 bg-slate-50 px-4 py-3 text-sm font-semibold text-slate-900">
                  Indexed Organizational Documents ({docs.length})
                </div>
                <div className="divide-y divide-slate-200">
                  {docs.map((doc) => (
                    <div
                      key={doc.id}
                      className="flex items-center justify-between gap-3 px-4 py-3 text-sm"
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <FileText className="h-4 w-4 shrink-0 text-teal-700" />
                          <span className="truncate font-medium text-slate-900">{doc.title}</span>
                          <StatusBadge label={doc.doc_type} tone="accent" />
                        </div>
                        <div className="mt-0.5 text-xs text-slate-500">
                          {doc.file_name} | {doc.chunk_count} chunks
                        </div>
                      </div>
                      {canManage ? (
                        <button
                          type="button"
                          onClick={() => void handleDelete(doc.id)}
                          className="rounded p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                          title="Delete document"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      ) : null}
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </div>

          <div className="lg:col-span-5">
            {canManage ? (
              <Card className="p-5">
                <h2 className="text-sm font-semibold text-slate-900">
                  Upload Policy / Contract / Guideline
                </h2>
                <p className="mt-1 text-xs text-slate-500">
                  Supports PDF, TXT, and Markdown. Documents are chunked with section/page metadata
                  and strictly isolated to your organization.
                </p>
                <form onSubmit={handleUpload} className="mt-4 space-y-3">
                  <div>
                    <label className="text-xs font-medium text-slate-600">Document Title</label>
                    <input
                      required
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                      placeholder="Global Procurement Approval Policy 2026"
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-600">Document Type</label>
                    <select
                      value={docType}
                      onChange={(e) => setDocType(e.target.value as KnowledgeDocType)}
                      className="mt-1 w-full rounded-md border border-slate-300 px-3 py-1.5 text-sm"
                    >
                      <option value="policy">Procurement Policy</option>
                      <option value="contract">Historical Contract</option>
                      <option value="guideline">Internal Guideline</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-slate-600">
                      File (PDF, TXT, MD)
                    </label>
                    <input
                      required
                      type="file"
                      accept=".pdf,.txt,.md"
                      onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                      className="mt-1 block w-full text-xs text-slate-600"
                    />
                  </div>
                  <button
                    type="submit"
                    disabled={uploading || !file}
                    className="inline-flex w-full items-center justify-center gap-2 rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:opacity-50"
                  >
                    <UploadCloud className="h-4 w-4" />
                    {uploading ? "Chunking & Embedding..." : "Index Document"}
                  </button>
                </form>
              </Card>
            ) : null}
          </div>
        </div>
      </div>
    </AuthenticatedShell>
  );
}
