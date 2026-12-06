from decimal import Decimal

from app.schemas.extraction import ExtractedLineItemSchema, ExtractedQuotationSchema
from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users
from app.services.pricing_engine import compute_quotation_financials


def _login(client, email: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    assert res.status_code == 200
    return res.json()["data"]


def test_deterministic_financial_math_all_components():
    extracted = ExtractedQuotationSchema(
        supplier_reference="QT-MATH-100",
        currency="USD",
        line_items=[
            ExtractedLineItemSchema(
                product_name="Servo Actuator",
                quantity=Decimal("3"),
                unit_price=Decimal("410.55"),
                tax_rate_percent=Decimal("12.5"),
            ),
            ExtractedLineItemSchema(
                product_name="Encoder Cable",
                quantity=Decimal("6"),
                unit_price=Decimal("25.00"),
                tax_rate_percent=Decimal("5.0"),
            ),
        ],
        shipping_cost=Decimal("75.00"),
        discount_amount=Decimal("50.00"),
    )
    totals = compute_quotation_financials(extracted, pr_estimated_budget=Decimal("1800.00"))
    # Line 1: 3 * 410.55 = 1231.65, tax 12.5% = 153.96
    # Line 2: 6 * 25.00 = 150.00, tax 5.0% = 7.50
    # Subtotal = 1381.65, Total Tax = 161.46
    # Grand = 1381.65 + 161.46 + 75.00 - 50.00 = 1568.11
    assert Decimal(totals["subtotal"]) == Decimal("1381.65")
    assert Decimal(totals["total_tax"]) == Decimal("161.46")
    assert Decimal(totals["grand_total"]) == Decimal("1568.11")
    assert Decimal(totals["variance_vs_budget"]) == Decimal("-231.89")
    assert Decimal(totals["estimated_savings"]) == Decimal("231.89")
    assert totals["within_budget"] is True


def test_extraction_missing_fields_and_corrupt_file_rejection(client, db_session):
    seed_demo_orgs_and_users(db_session)
    mgr = _login(client, "manager@apex.demo")["access_token"]

    sup = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "name": "Minimal Quote Vendor",
            "code": "SUP-MIN",
            "contact_name": "Sam",
            "contact_email": "sam@min.test",
        },
    ).json()["data"]

    pr = client.post(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "title": "Missing Field Extraction Test",
            "department": "R&D",
            "priority": "low",
            "estimated_budget": 3000,
            "expected_delivery_date": "2026-12-30",
            "line_items": [
                {"item_name": "Bearing", "quantity": 5, "unit": "pcs", "target_unit_price": 200}
            ],
            "submit_immediately": True,
        },
    ).json()["data"]

    # Missing delivery lead days, payment terms, warranty -> flagged cleanly without hallucination
    sparse_txt = b"Bearing | qty: 5 | unit price: $180.00\n"
    res = client.post(
        f"/api/v1/purchase-requests/{pr['id']}/quotations",
        headers={"Authorization": f"Bearer {mgr}"},
        data={"supplier_id": sup["id"]},
        files={"file": ("sparse.txt", sparse_txt, "text/plain")},
    )
    assert res.status_code == 201
    data = res.json()["data"]
    assert "delivery_lead_days" in data["missing_fields"]
    assert "payment_terms" in data["missing_fields"]
    assert data["extracted_payload"]["delivery_lead_days"] is None

    # Disallowed executable extension rejected cleanly (422)
    bad_ext = client.post(
        f"/api/v1/purchase-requests/{pr['id']}/quotations",
        headers={"Authorization": f"Bearer {mgr}"},
        data={"supplier_id": sup["id"]},
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad_ext.status_code == 422

    # Unparseable non-quotation text fails strict schema validation (422)
    garbage = client.post(
        f"/api/v1/purchase-requests/{pr['id']}/quotations",
        headers={"Authorization": f"Bearer {mgr}"},
        data={"supplier_id": sup["id"]},
        files={"file": ("notes.txt", b"Hello team, please call me tomorrow.", "text/plain")},
    )
    assert garbage.status_code == 422


def test_five_role_rbac_permission_matrix_summary(client, db_session):
    seed_demo_orgs_and_users(db_session)
    tokens = {
        "super_admin": _login(client, "superadmin@vendraflow.demo")["access_token"],
        "org_admin": _login(client, "admin@apex.demo")["access_token"],
        "procurement_manager": _login(client, "manager@apex.demo")["access_token"],
        "employee": _login(client, "employee@apex.demo")["access_token"],
        "approver": _login(client, "approver@apex.demo")["access_token"],
    }

    # /organizations POST allowed ONLY for super_admin
    for role, tok in tokens.items():
        res = client.post(
            "/api/v1/organizations",
            headers={"Authorization": f"Bearer {tok}"},
            json={"name": f"Org-{role}", "slug": f"org-{role.replace('_', '-')}"},
        )
        assert res.status_code == (201 if role == "super_admin" else 403)

    # /knowledge-base/documents POST allowed for super_admin, org_admin, procurement_manager
    for role, tok in tokens.items():
        res = client.post(
            "/api/v1/knowledge-base/documents",
            headers={"Authorization": f"Bearer {tok}"},
            data={"title": f"Policy-{role}", "doc_type": "policy"},
            files={"file": ("p.md", b"# Policy\nStandard Net 30.\n", "text/markdown")},
        )
        expected = 201 if role in {"super_admin", "org_admin", "procurement_manager"} else 403
        assert res.status_code == expected
