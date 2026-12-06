# MC0.2.2 - Mandatory Tenant-Scoped Base Repository

**Module:** M0-foundation-infra | **Chunk:** C0.2-database-core-migrations

## 6-Layer Lifecycle Specification
1. **DB / Repository (`backend/app/repositories/base.py`):**
   - `TenantRepository(Generic[ModelT])`: every method (`get_by_id`, `list`, `count`, `delete`, `update`) requires `organization_id: Optional[UUID]`.
   - Unless `allow_cross_tenant=True` (explicitly restricted to `super_admin` global views without `X-Organization-Id`), `organization_id` CANNOT be `None`—raises `TenantIsolationError` if omitted.
   - Automatically appends `.where(model.organization_id == organization_id)` to every SQLAlchemy select/update/delete.
2. **Cross-Module Connections:** Subclassed by `SupplierRepository`, `PurchaseRequestRepository`, `QuotationRepository`, `KnowledgeRepository`, `WorkflowRepository`, `PurchaseOrderRepository`, `AILogRepository`.

## Verification Gate
- Unit test verifying attempting `get_by_id(org_b_id, resource_belonging_to_org_a)` returns `None`, and calling without `org_id` raises `TenantIsolationError`.
