def test_register_creates_pending_user(client):
    res = client.post(
        "/api/auth/register",
        json={
            "username": "hik.user1",
            "password": "pass1234",
            "email": "u1@example.com",
            "display_name": "用户一",
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["username"] == "hik.user1"
    assert body["status"] == "pending_approval"


def test_guest_write_returns_401(client):
    res = client.post(
        "/api/materials",
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874348",
        },
    )
    assert res.status_code == 401


def test_pending_user_cannot_call_write_endpoint(client):
    client.post(
        "/api/auth/register",
        json={
            "username": "hik.pending",
            "password": "pass1234",
            "email": "p@example.com",
        },
    )
    login = client.post(
        "/api/auth/login",
        json={"username": "hik.pending", "password": "pass1234"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    res = client.post(
        "/api/materials",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874349",
        },
    )
    assert res.status_code == 403


def test_approve_then_login_ok(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "username": "hik.ok",
            "password": "pass1234",
            "email": "ok@example.com",
        },
    )
    user_id = reg.json()["id"]
    admin_login = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    admin_token = admin_login.json()["access_token"]
    approve = client.post(
        f"/api/admin/users/{user_id}/approve",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert approve.status_code == 200
    assert approve.json()["status"] == "active"

    user_login = client.post(
        "/api/auth/login",
        json={"username": "hik.ok", "password": "pass1234"},
    )
    assert user_login.status_code == 200
    token = user_login.json()["access_token"]
    # active user still cannot create materials (admin-only); use me endpoint
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["status"] == "active"
