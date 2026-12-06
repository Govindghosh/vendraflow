# MC8.3.1 - 15+ AI Evaluation Runner & Documented Results Report

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.3-ai-eval-suite-and-submission

## Lifecycle Specification
- **Evaluation Harness (`evals/scenarios.json`, `evals/run_evals.py`):**
  - Executes all 17 scenarios defined in `docx/audits/security-and-evals-matrix.md`:
    - Extraction accuracy (PDF, MD, missing fields, corrupt input)
    - Deterministic financial math
    - Supplier comparison & weight sensitivity
    - Policy RAG retrieval & mandatory source citations & empty-result honesty
    - Prompt injection defense (`EVAL-11` mandatory demo scenario + `EVAL-12` tool abuse)
    - Cross-org retrieval isolation (`EVAL-13`)
    - RBAC tool denial (`EVAL-14`)
    - Failed stage resume + HITL correction + Model fallback (`EVAL-15`..`EVAL-17`)
  - Outputs `evals/results.json` and `evals/report.md` summarizing: Scenario ID, Category, Expected Result, Actual Result, Pass/Fail, Latency (ms), Tokens, Estimated Cost (USD).

## Verification Gate
- `python evals/run_evals.py` exits 0 with `17/17` scenarios passing and fresh `evals/report.md` generated.
