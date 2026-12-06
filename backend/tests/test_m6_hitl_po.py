from decimal import Decimal

from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users


def _token(client, email: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    return res.json()["data"]["access_token"]


def _setup_paused_workflow(client):
    mgr = _token(client, "manager@apex.demo")
    policy_md = b"# Policy\nNet 30 preferred; orders above $25,000 require Approver.\n"
    client.post(
        "/api/v1/knowledge-base/documents",
        headers={"Authorization": f"Bearer {mgr}"},
        data={"title": "Apex Policy", "doc_type": "policy"},
        files={"file": ("policy.md", policy_md, "text/markdown")},
    )
    sup = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "name": "Apex Bearings Ltd",
            "code": "SUP-BRG",
            "contact_name": "Kiran",
            "contact_email": "kiran@bearings.test",
            "payment_terms": "Net 30",
            "default_lead_time_days": 10,
        },
    ).json()["data"]

    pr = client.post(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "title": "High Speed Bearings",
            "department": "Maintenance",
            "priority": "medium",
            "estimated_budget": 8000,
            "expected_delivery_date": "2026-12-29",
            "line_items": [
                {
                    "item_name": "Ceramic Bearing",
                    "quantity": 10,
                    "unit": "pcs",
                    "target_unit_price": 600,
                }
            ],
            "submit_immediately": True,
        },
    ).json()["data"]

    quote_md = (
        b"Quotation Ref: QT-BRG-1\n"
        b"Ceramic Bearing | qty: 10 | unit price: $550.00 | tax: 10%\n"
        b"Delivery: 10 days\n"
        b"Payment Terms: Net 30\n"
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
    return mgr, sup, pr, q, wf


def test_hitl_correction_approval_and_immutable_po_snapshot(client, db_session):
    seed_demo_orgs_and_users(db_session)
    mgr, sup, pr, q, wf = _setup_paused_workflow(client)
    approver = _token(client, "approver@apex.demo")
    emp = _token(client, "employee@apex.demo")
    nova_app = _token(client, "approver@nova.demo")

    assert wf["status"] == "paused_hitl"

    # Cannot finalize PO before HITL approval (409 HITL_APPROVAL_REQUIRED)
    premature = client.post(
        "/api/v1/purchase-orders/finalize",
        headers={"Authorization": f"Bearer {approver}"},
        json={"workflow_run_id": wf["id"]},
    )
    assert premature.status_code == 409
    assert premature.json()["error"]["code"] == "HITL_APPROVAL_REQUIRED"

    # Employee cannot submit HITL decision (403)
    emp_block = client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {emp}"},
        json={"decision": "approved", "comments": "No"},
    )
    assert emp_block.status_code == 403

    # Manager cannot give final approval (403), only corrections
    mgr_approve_block = client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {mgr}"},
        json={"decision": "approved", "comments": "Self approve"},
    )
    assert mgr_approve_block.status_code == 403

    # Manager corrects unit price from $550 -> $500 -> triggers deterministic recalculation
    corr = client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {mgr}"},
        json={
            "decision": "corrected",
            "selected_quotation_id": q["id"],
            "comments": "Negotiated $50/unit discount",
            "approve_after_correction": False,
            "corrections": {
                "delivery_lead_days": 8,
                "line_updates": [{"product_name": "Ceramic Bearing", "unit_price": 500}],
            },
        },
    )
    assert corr.status_code == 200
    assert corr.json()["data"]["workflow_status"] == "paused_hitl"

    # Verify quotation totals recalculated: 10 * 500 = 5000 + 10% tax = 5500.00
    updated_q = client.get(
        f"/api/v1/quotations/{q['id']}",
        headers={"Authorization": f"Bearer {mgr}"},
    ).json()["data"]
    assert Decimal(updated_q["deterministic_totals"]["grand_total"]) == Decimal("5500.00")

    # Approver approves & issues immutable PO
    approved = client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {approver}"},
        json={
            "decision": "approved",
            "selected_quotation_id": q["id"],
            "comments": "Verified corrected price & policy citations.",
        },
    )
    assert approved.status_code == 200
    po = approved.json()["data"]["purchase_order"]
    assert po is not None
    assert Decimal(po["grand_total"]) == Decimal("5500.00")
    assert po["immutable_snapshot"]["supplier_snapshot"]["name"] == "Apex Bearings Ltd"
    assert len(po["immutable_snapshot"]["approval_history"]) == 2
    assert len(po["immutable_snapshot"]["policy_references"]) >= 1

    # Mutating supplier profile afterward NEVER alters the immutable PO snapshot
    client.patch(
        f"/api/v1/suppliers/{sup['id']}",
        headers={"Authorization": f"Bearer {mgr}"},
        json={"name": "Renamed Vendor Should Not Leak"},
    )
    fetched_po = client.get(
        f"/api/v1/purchase-orders/{po['id']}",
        headers={"Authorization": f"Bearer {approver}"},
    ).json()["data"]
    assert (
        fetched_po["immutable_snapshot"]["supplier_snapshot"]["name"] == "Apex Bearings Ltd"
    )

    # Cross-tenant isolation on PO
    cross_po = client.get(
        f"/api/v1/purchase-orders/{po['id']}",
        headers={"Authorization": f"Bearer {nova_app}"},
    )
    assert cross_po.status_code == 404


def test_hitl_rejection_flow(client, db_session):
    seed_demo_orgs_and_users(db_session)
    _, _, pr, q, wf = _setup_paused_workflow(client)
    approver = _token(client, "approver@apex.demo")

    rej = client.post(
        f"/api/v1/workflows/{wf['id']}/hitl-decision",
        headers={"Authorization": f"Bearer {approver}"},
        json={
            "decision": "rejected",
            "selected_quotation_id": q["id"],
            "comments": "Defer capital spend to Q1.",
        },
    )
    assert rej.status_code == 200
    assert rej.json()["data"]["workflow_status"] == "rejected"
    assert rej.json()["data"]["purchase_order"] is None

    pr_after = client.get(
        f"/api/v1/purchase-requests/{pr['id']}",
        headers={"Authorization": f"Bearer {approver}"},
    ).json()["data"]
    assert pr_after["status"] == "rejected"
