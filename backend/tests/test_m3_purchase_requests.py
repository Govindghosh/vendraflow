from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users


def _token(client, email: str) -> tuple[str, str]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    data = res.json()["data"]
    return data["access_token"], data["user"]["organization_id"]


def _pr_payload(title: str, submit: bool = False):
    return {
        "title": title,
        "department": "CNC Production",
        "priority": "high",
        "estimated_budget": 12000,
        "currency": "USD",
        "expected_delivery_date": "2026-12-25",
        "justification": "Urgent spindle tooling replacement",
        "supporting_notes": "Spec rev 2.1",
        "supporting_docs": [{"name": "spindle-spec.pdf", "reference_note": "Approved BOM"}],
        "line_items": [
            {
                "item_name": "Carbide End Mill 10mm",
                "sku_or_spec": "CEM-10",
                "quantity": 50,
                "unit": "pcs",
                "target_unit_price": 180,
            }
        ],
        "submit_immediately": submit,
    }


def test_pr_lifecycle_rbac_and_tenant_isolation(client, db_session):
    seed_demo_orgs_and_users(db_session)
    emp1, _ = _token(client, "employee@apex.demo")
    emp2, _ = _token(client, "employee2@apex.demo")
    mgr, _ = _token(client, "manager@apex.demo")
    approver, _ = _token(client, "approver@apex.demo")
    nova_mgr, nova_org_id = _token(client, "manager@nova.demo")

    # Approver cannot create a PR (403)
    blocked = client.post(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {approver}"},
        json=_pr_payload("Blocked PR"),
    )
    assert blocked.status_code == 403

    # Employee 1 creates a draft PR
    created = client.post(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {emp1}"},
        json=_pr_payload("CNC Spindle Tooling"),
    )
    assert created.status_code == 201
    pr_id = created.json()["data"]["id"]
    assert created.json()["data"]["status"] == "draft"

    # Employee 2 in same org cannot view Employee 1's PR
    emp2_get = client.get(
        f"/api/v1/purchase-requests/{pr_id}",
        headers={"Authorization": f"Bearer {emp2}"},
    )
    assert emp2_get.status_code == 404

    # Employee 1 updates draft and submits
    patched = client.patch(
        f"/api/v1/purchase-requests/{pr_id}",
        headers={"Authorization": f"Bearer {emp1}"},
        json={"title": "CNC Spindle Tooling Updated"},
    )
    assert patched.status_code == 200
    assert patched.json()["data"]["title"] == "CNC Spindle Tooling Updated"

    submitted = client.post(
        f"/api/v1/purchase-requests/{pr_id}/submit",
        headers={"Authorization": f"Bearer {emp1}"},
        json={"comment": "Ready for sourcing"},
    )
    assert submitted.status_code == 200
    assert submitted.json()["data"]["status"] == "submitted"

    # Invalid transition: cannot jump directly from submitted -> approved (409)
    invalid = client.post(
        f"/api/v1/purchase-requests/{pr_id}/approve",
        headers={"Authorization": f"Bearer {approver}"},
        json={"comment": "Skip review"},
    )
    assert invalid.status_code == 409

    # Manager starts review -> Approver approves
    reviewed = client.post(
        f"/api/v1/purchase-requests/{pr_id}/review",
        headers={"Authorization": f"Bearer {mgr}"},
        json={"comment": "Budget verified"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["data"]["status"] == "under_review"

    approved = client.post(
        f"/api/v1/purchase-requests/{pr_id}/approve",
        headers={"Authorization": f"Bearer {approver}"},
        json={"comment": "Approved by finance"},
    )
    assert approved.status_code == 200
    assert approved.json()["data"]["status"] == "approved"
    assert len(approved.json()["data"]["status_history"]) == 4

    # Cross-tenant isolation + X-Organization-Id spoofing
    cross = client.get(
        f"/api/v1/purchase-requests/{pr_id}",
        headers={"Authorization": f"Bearer {nova_mgr}"},
    )
    assert cross.status_code == 404

    spoof = client.get(
        "/api/v1/purchase-requests",
        headers={"Authorization": f"Bearer {emp1}", "X-Organization-Id": nova_org_id},
    )
    assert spoof.status_code == 403
    assert spoof.json()["error"]["code"] == "TENANT_ISOLATION_VIOLATION"
