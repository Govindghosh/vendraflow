from decimal import Decimal

from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users


def _token(client, email: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    return res.json()["data"]["access_token"]


def test_dashboard_10_metrics_and_observability_isolation(client, db_session):
    seed_demo_orgs_and_users(db_session)
    mgr = _token(client, "manager@apex.demo")
    approver = _token(client, "approver@apex.demo")
    emp = _token(client, "employee@apex.demo")
    nova_mgr = _token(client, "manager@nova.demo")

    # Create supplier, PR ($10,000 budget), upload quote ($5,500), run workflow, approve PO
    sup = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "name": "Metric Vendor Co",
            "code": "SUP-MET",
            "contact_name": "Lee",
            "contact_email": "lee@metric.test",
        },
    ).json()["data"]

    pr = client.post(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "title": "Dashboard Metric PR",
            "department": "Ops",
            "priority": "medium",
            "estimated_budget": 10000,
            "expected_delivery_date": "2026-12-30",
            "line_items": [
                {
                    "item_name": "Sensor Module",
                    "quantity": 10,
                    "unit": "pcs",
                    "target_unit_price": 800,
                }
            ],
            "submit_immediately": True,
        },
    ).json()["data"]

    quote_md = (
        b"Sensor Module | qty: 10 | unit price: $500.00 | tax: 10%\n"
        b"Delivery: 10 days\n"
        b"Payment Terms: Net 30\n"
        b"SECRET_DOC_CONTENT_NEVER_LEAK\n"
    )
    q = client.post(
        f"/api/v1/purchase-requests/{pr['id']}/quotations",
        headers={"Authorization": f"Bearer {mgr}"},
        data={"supplier_id": sup["id"]},
        files={"file": ("quote.md", quote_md, "text/markdown")},
    ).json()["data"]

    wf = client.post(
        "/api/v1/workflows/run",
        headers={"Authorization": f"Bearer {mgr}"},
        json={"purchase_request_id": pr["id"], "execute_sync": True},
    ).json()["data"]

    client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {approver}"},
        json={"decision": "approved", "selected_quotation_id": q["id"], "comments": "LGTM"},
    )

    # Apex Dashboard verifies all 10 required metrics
    apex_dash = client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": f"Bearer {mgr}"},
    )
    assert apex_dash.status_code == 200
    d = apex_dash.json()["data"]
    assert d["total_purchase_requests"] == 1
    assert d["active_suppliers"] == 1
    assert d["pending_approvals"] == 0
    assert d["approved_purchase_orders"] == 1
    assert Decimal(d["total_procurement_expenses"]) == Decimal("5500.00")
    assert Decimal(d["estimated_savings"]) == Decimal("4500.00")
    assert d["ai_requests"] >= 3
    assert d["token_consumption"] > 0
    assert Decimal(d["estimated_ai_costs_usd"]) > Decimal("0")
    assert d["average_processing_time_ms"] > 0

    # Nova Dashboard remains isolated at zeros
    nova_dash = client.get(
        "/api/v1/dashboard/summary",
        headers={"Authorization": f"Bearer {nova_mgr}"},
    ).json()["data"]
    assert nova_dash["total_purchase_requests"] == 0
    assert nova_dash["ai_requests"] == 0

    # Employee cannot access AI observability (403)
    emp_obs = client.get(
        "/api/v1/observability/logs",
        headers={"Authorization": f"Bearer {emp}"},
    )
    assert emp_obs.status_code == 403

    # Observability logs contain traces but NEVER leak raw confidential document content
    obs = client.get(
        "/api/v1/observability/logs",
        headers={"Authorization": f"Bearer {mgr}"},
    )
    assert obs.status_code == 200
    assert obs.json()["data"]["summary"]["total_requests"] >= 3
    assert "SECRET_DOC_CONTENT_NEVER_LEAK" not in obs.text
