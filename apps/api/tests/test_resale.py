from io import BytesIO


def _admin_headers(client):
    login = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _active_user(client, username):
    reg = client.post(
        "/api/auth/register",
        json={"username": username, "password": "pass1234", "email": f"{username}@ex.com"},
    )
    admin = _admin_headers(client)
    client.post(f"/api/admin/users/{reg.json()['id']}/approve", headers=admin)
    login = client.post("/api/auth/login", json={"username": username, "password": "pass1234"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_pre_borrow_resale_has_no_deposit(client):
    admin = _admin_headers(client)
    material = client.post(
        "/api/materials",
        headers=admin,
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874501",
        },
    ).json()
    headers = _active_user(client, "hik.r1")
    files = [("files", ("proof.pdf", BytesIO(b"%PDF-1.4"), "application/pdf"))]
    res = client.post(
        "/api/resales",
        headers=headers,
        data={"barcode": material["barcode"]},
        files=files,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["from_borrow"] is False
    assert "deposit" not in body or body.get("deposit") is None

    approved = client.post(f"/api/admin/resales/{body['id']}/approve", headers=admin)
    assert approved.status_code == 200
    assert client.get(f"/api/materials/by-barcode/{material['barcode']}").json()["status"] == "resold"