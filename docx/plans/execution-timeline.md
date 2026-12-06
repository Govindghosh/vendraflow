# VendraFlow - Execution Timeline and Commit Roadmap

**Deadline:** Monday, 7 December 2026, 6:00 PM IST  
**Locked Stack:** FastAPI + LangGraph (Python) + PostgreSQL 16 (`pgvector`) + Next.js (App Router, TypeScript, Tailwind CSS) + Gemini 2.5 Flash (with fallback & `AI_PROVIDER=mock`)  
**Execution Cadence:** Execute full modules cleanly (`M0 -> M1 -> Demo Users Seed -> M2 -> M3 -> M4 -> M5 -> Full Synthetic Seeder -> M6 -> M7 -> M8`), verifying every gate and committing/pushing progressively to `origin main`.

---

## Target Pacing Windows (IST)

| Window (IST) | Target Modules & Chunks | Key Verification & Seed Milestones | Git Commit & Push Target |
|---|---|---|---|
| **Sun 1:00 PM - 6:00 PM** | `M0` (`C0.1`->`C0.3`) + `M1` (`C1.1`->`C1.3`) + **Demo Seed** + `M2` (`C2.1`->`C2.2`) + `M3` (`C3.1`->`C3.2`) | Strict `.gitignore`, Docker Compose + pgvector, FastAPI + Next.js skeletons, TenantRepository, LLMGateway (`gemini`+`mock`), `ai_execution_logs`, JWT + 5-role RBAC + Login Demo Switcher, **Seed 3 orgs + 5-role demo users right after M1**, Supplier directory/compare, PR lifecycle UI. | Push after `M0`, `M1+DemoSeed`, `M2`, `M3` |
| **Sun 6:30 PM - 11:30 PM** | `M4` (`C4.1`->`C4.2`) + `M5` (`C5.1`->`C5.3`) | PDF/TXT/MD quotation parser, untrusted delimiter + injection scanner + strict schema extraction, Hybrid RRF RAG (`pgvector` + `tsvector`) with citations, Decimal pricing/scoring engine + weight sliders, 3 permission-checked tools, LangGraph 3-agent parallel workflow + `PostgresSaver` + stage-level resume. | Push after `M4`, `M5` |
| **Mon 8:30 AM - 1:00 PM** | **Full Synthetic Seeder** + `M6` (`C6.1`->`C6.2`) + `M7` (`C7.1`->`C7.2`) | **Run full seeder right after M5** (30+ suppliers, 50+ PRs, 30+ quotes incl. poisoned quote, 10+ policies, 20+ POs) so M6/M7 verify on live data; HITL review/corrections/approve/reject + workflow inspector + immutable PO snapshots + Executive Dashboard + AI Observability UI. | Push after `FullSeed+M6`, `M7` |
| **Mon 1:00 PM - 4:00 PM** | `M8` (`C8.2`->`C8.3`) | Automated `pytest` suite (isolation, RBAC, math, schemas, injection, Stage-3 recovery), 17-scenario AI evaluation runner -> `evals/results.json` & `evals/report.md`, Mermaid architecture diagram, GitHub Actions CI, `<10` commands `README.md`. | Push after `M8` tests/evals/docs |
| **Mon 4:00 PM - 5:30 PM** | Final Verification & Submission | Fresh-clone Docker verification, record 7-8 min walkthrough demo (prompt injection + HITL + stage resume + architecture), upload to Google Drive ("Anyone with the link"), submit before 6:00 PM IST. | Final polish push |
