from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users


def _token(client, email: str) -> tuple[str, str]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    data = res.json()["data"]
    return data["access_token"], data["user"]["organization_id"]


def _supplier_payload(code: str, name: str, rating: str = "4.60", lead_days: int = 10):
    return {
        "name": name,
        "code": code,
        "contact_name": "Alex Rivera",
        "contact_email": f"{code.lower()}@vendor.test",
        "contact_phone": "+1-555-0100",
        "categories": ["CNC Tooling", "Industrial Metals"],
        "supplied_products": [
            {"name": "Carbide End Mill", "sku": "CEM-10", "unit_price_hint": 42.5}
        ],
        "payment_terms": "Net 30",
        "default_lead_time_days": lead_days,
        "delivery_performance_score": "94.50",
        "quality_rating": rating,
        "risk_level": "low",
        "notes": "ISO 9001 certified",
    }


def test_supplier_crud_search_compare_and_rbac(client, db_session):
    seed_demo_orgs_and_users(db_session)
    apex_mgr, _ = _token(client, "manager@apex.demo")
    apex_emp, _ = _token(client, "employee@apex.demo")
    nova_mgr, nova_org_id = _token(client, "manager@nova.demo")

    # Employee cannot create supplier (403)
    emp_create = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {apex_emp}"},
        json=_supplier_payload("SUP-01", "Blocked Vendor"),
    )
    assert emp_create.status_code == 403

    # Manager creates 2 suppliers in Apex
    s1 = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {apex_mgr}"},
        json=_supplier_payload("SUP-01", "Precision Metals Inc", rating="4.80", lead_days=7),
    )
    assert s1.status_code == 201
    s1_id = s1.json()["data"]["id"]

    # Duplicate code in same org rejected (409)
    dup = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {apex_mgr}"},
        json=_supplier_payload("SUP-01", "Duplicate Vendor"),
    )
    assert dup.status_code == 409

    # Same code allowed in different org (Nova)
    nova_s1 = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {nova_mgr}"},
        json=_supplier_payload("SUP-01", "Nova Metals"),
    )
    assert nova_s1.status_code == 201

    s2 = client.post(
        "/api/v1/suppliers",
        headers={"Authorization": f"Bearer {apex_mgr}"},
        json=_supplier_payload("SUP-02", "Allied Fasteners", rating="3.90", lead_days=14),
    )
    assert s2.status_code == 201
    s2_id = s2.json()["data"]["id"]

    # Search & filter
    search = client.get(
        "/api/v1/suppliers?q=Precision&min_rating=4.5",
        headers={"Authorization": f"Bearer {apex_emp}"},
    )
    assert search.status_code == 200
    assert search.json()["meta"]["total"] == 1
    assert search.json()["data"][0]["code"] == "SUP-01"

    # Compare 2 suppliers
    cmp_res = client.post(
        "/api/v1/suppliers/compare",
        headers={"Authorization": f"Bearer {apex_emp}"},
        json={"supplier_ids": [s1_id, s2_id]},
    )
    assert cmp_res.status_code == 200
    assert cmp_res.json()["data"]["best_overall_supplier_id"] == s1_id

    # Cross-tenant isolation + X-Organization-Id spoofing
    cross_get = client.get(
        f"/api/v1/suppliers/{s1_id}",
        headers={"Authorization": f"Bearer {nova_mgr}"},
    )
    assert cross_get.status_code == 404

    spoof_get = client.get(
        "/api/v1/suppliers",
        headers={
            "Authorization": f"Bearer {apex_emp}",
            "X-Organization-Id": nova_org_id,
        },
    )
    assert spoof_get.status_code == 403
    assert spoof_get.json()["error"]["code"] == "TENANT_ISOLATION_VIOLATION"
