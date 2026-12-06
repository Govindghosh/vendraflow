from app.core.security import decode_token
from app.models.user import UserRole
from app.seeds.demo_users import DEMO_PASSWORD, seed_demo_orgs_and_users


def _login(client, email: str, password: str = DEMO_PASSWORD):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_demo_seeder_is_idempotent_and_creates_all_roles(db_session):
    first = seed_demo_orgs_and_users(db_session)
    assert first["orgs_created"] == 3
    assert first["users_created"] == 21

    second = seed_demo_orgs_and_users(db_session)
    assert second["orgs_created"] == 0
    assert second["users_created"] == 0


def test_jwt_claims_and_me_endpoint(client, db_session):
    seed_demo_orgs_and_users(db_session)
    res = _login(client, "manager@apex.demo")
    assert res.status_code == 200
    body = res.json()["data"]
    assert body["user"]["role"] == UserRole.PROCUREMENT_MANAGER.value
    assert body["user"]["organization_name"] == "Apex Manufacturing Corp"

    claims = decode_token(body["access_token"], expected_type="access")
    assert claims["organization_id"] == body["user"]["organization_id"]
    assert claims["role"] == "procurement_manager"

    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {body['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["data"]["email"] == "manager@apex.demo"


def test_cross_tenant_isolation_and_rbac_matrix(client, db_session):
    seed_demo_orgs_and_users(db_session)

    apex_admin = _login(client, "admin@apex.demo").json()["data"]
    apex_manager = _login(client, "manager@apex.demo").json()["data"]
    apex_employee = _login(client, "employee@apex.demo").json()["data"]
    apex_approver = _login(client, "approver@apex.demo").json()["data"]
    nova_admin = _login(client, "admin@nova.demo").json()["data"]
    super_admin = _login(client, "superadmin@vendraflow.demo").json()["data"]
    nova_org_id = nova_admin["user"]["organization_id"]

    # Non-super-admin roles spoofing X-Organization-Id header must all be rejected (403)
    for actor in (apex_admin, apex_manager):
        spoof_res = client.get(
            "/api/v1/users",
            headers={
                "Authorization": f"Bearer {actor['access_token']}",
                "X-Organization-Id": nova_org_id,
            },
        )
        assert spoof_res.status_code == 403
        assert spoof_res.json()["error"]["code"] == "TENANT_ISOLATION_VIOLATION"

    # Employee & Approver cannot even view /users (403 RBAC) and stay org-locked on /organizations
    for restricted in (apex_employee, apex_approver):
        emp_users = client.get(
            "/api/v1/users",
            headers={
                "Authorization": f"Bearer {restricted['access_token']}",
                "X-Organization-Id": nova_org_id,
            },
        )
        assert emp_users.status_code == 403

        orgs_view = client.get(
            "/api/v1/organizations",
            headers={
                "Authorization": f"Bearer {restricted['access_token']}",
                "X-Organization-Id": nova_org_id,
            },
        )
        assert orgs_view.status_code == 200
        assert len(orgs_view.json()["data"]) == 1
        assert orgs_view.json()["data"][0]["id"] == restricted["user"]["organization_id"]

    # Org Admin sees only users in own org
    apex_users = client.get(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {apex_admin['access_token']}"},
    ).json()["data"]
    assert all(
        u["organization_id"] == apex_admin["user"]["organization_id"] for u in apex_users
    )

    # Org Admin cannot elevate a user to super_admin or create inside another org
    elevate_res = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {apex_admin['access_token']}"},
        json={
            "email": "hack@apex.demo",
            "full_name": "Bad Actor",
            "password": "StrongPassword123",
            "role": "super_admin",
            "department": "IT",
        },
    )
    assert elevate_res.status_code == 403

    cross_create_res = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {apex_admin['access_token']}"},
        json={
            "organization_id": nova_org_id,
            "email": "cross@nova.demo",
            "full_name": "Cross Tenant",
            "password": "StrongPassword123",
            "role": "employee",
            "department": "IT",
        },
    )
    assert cross_create_res.status_code == 403

    # Super Admin can list all organizations and scope via header
    orgs = client.get(
        "/api/v1/organizations",
        headers={"Authorization": f"Bearer {super_admin['access_token']}"},
    ).json()["data"]
    assert len(orgs) == 3

    nova_scoped = client.get(
        "/api/v1/users",
        headers={
            "Authorization": f"Bearer {super_admin['access_token']}",
            "X-Organization-Id": nova_org_id,
        },
    ).json()["data"]
    assert len(nova_scoped) == 7
    assert all(u["organization_id"] == nova_org_id for u in nova_scoped)
