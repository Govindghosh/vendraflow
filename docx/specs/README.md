# VendraFlow - Module, Chunk, and Mini-Chunk Execution Guide

This directory (`docx/specs/`) breaks down the entire VendraFlow platform into **9 Modules (`M0`-`M8`)**, **20 Chunks**, and **40 Mini-Chunks**.

## How to Use This Blueprint
1. Work strictly in sequence (`MC0.1.1 -> MC0.1.2 -> ... -> MC8.3.2`) so every dependency is already built and verified.
2. Each Mini-Chunk is a **vertical full-stack slice** specifying:
   - **DB / Schema**
   - **Repository / Service**
   - **Controller / DTO**
   - **Routes / RBAC**
   - **Client API / Types / State**
   - **Frontend UI / Page Wiring**
   - **Cross-Module Connections & Verification Gate**
3. Mark a mini-chunk `[-]` in `docx/task.md` when starting, verify every layer, mark `[x]`, update `docx/registry/<module>.md` and `docx/memory.md`, then move to the next mini-chunk.

## Module Dependency Graph

```
M0 (Infra, DB, TenantRepo, AI Gateway & Logs)
  |
  v
M1 (Auth, Orgs, Users, 5-Role RBAC & Login UI)
  |
  +---> M2 (Suppliers Directory & Profile)
  |       |
  |       v
  +---> M3 (Purchase Requests Lifecycle)
          |
          v
        M4 (Quotation Upload/Sanitizer/Extraction + Knowledge Base Hybrid RAG)
          |
          v
        M5 (Deterministic Pricing/Scoring + 3 Tools + LangGraph 3-Agent Workflow & Resume)
          |
          v
        M6 (HITL Review/Corrections + Immutable Purchase Orders)
          |
          v
        M7 (Executive Dashboard + AI Observability Console)
          |
          v
        M8 (Seeder + Automated Tests + 17 AI Evals + CI + README + Demo)
```
