# MC8.2.1 - Automated Tests: Multi-Tenant Isolation, 5-Role RBAC & Tool Permissions

**Module:** M8-seeder-evals-tests-submission | **Chunk:** C8.2-automated-test-suite

## Lifecycle Specification
- **Test File (`backend/tests/test_isolation_rbac.py`):**
  - Cross-org relational isolation: Org B token requesting Org A's PRs, Suppliers, Quotations, Workflows, POs, Observability Logs -> `404` / empty lists; spoofed `X-Organization-Id` header rejected with `403`.
  - Cross-org vector RAG isolation: Org A exclusive policy keyword queried by Org B -> `0` chunks & `0` citations returned.
  - 5-Role RBAC matrix tests across `/organizations`, `/users`, `/suppliers`, `/purchase-requests`, `/knowledge-base`, `/workflows/{id}/hitl-decision`, `/purchase-orders/finalize`.
  - AI tool permission tests: `employee` calling `prepare_draft_purchase_order` is blocked (`FORBIDDEN`).

## Verification Gate
- `pytest tests/test_isolation_rbac.py -v` passes 100% with zero skipped assertions.
