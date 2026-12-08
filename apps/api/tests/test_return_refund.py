from datetime import date, timedelta
from io import BytesIO


def _admin_headers(client):
    login = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _borrowed(client):
    admin = _admin_headers(client)
    material = client.post(
        "/api/materials",
        headers=admin,
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874601",
            "deposit_amount": 1000,
        },
    ).json()
    reg = client.post(
        "/api/auth/register",
        json={"username": "hik.ret", "password": "pass1234", "email": "ret@ex.com"},
    )
    client.post(f"/api/admin/users/{reg.json()['id']}/approve", headers=admin)
    headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'username': 'hik.ret', 'password': 'pass1234'}).json()['access_token']}"
    }
    due = (date.today() + timedelta(days=5)).isoformat()
    borrow = client.post(
        "/api/borrows",
        headers=headers,
        json={"barcode": material["barcode"], "due_date": due},
    ).json()
    client.post(
        f"/api/borrows/{borrow['id']}/deposit/screenshot",
        headers=headers,
        files={"file": ("a.jpg", BytesIO(b"x"), "image/jpeg")},
    )
    client.put(
        f"/api/borrows/{borrow['id']}/deposit",
        headers=headers,
        json={"amount": 1000, "order_no": "1"},
    )
    client.post(f"/api/borrows/{borrow['id']}/deposit/confirm", headers=headers)
    client.post(f"/api/admin/borrows/{borrow['id']}/approve", headers=admin)
    return headers, admin, material, borrow


def test_refund_request_before_accept_forbidden(client):
    headers, admin, material, borrow = _borrowed(client)
    res = client.post(f"/api/borrows/{borrow['id']}/deposit/refund-request", headers=headers)
    assert res.status_code == 409


def test_return_then_refund(client):
    headers, admin, material, borrow = _borrowed(client)
    ret = client.post(
        f"/api/borrows/{borrow['id']}/return",
        headers=headers,
        json={"barcode": material["barcode"]},
    )
    assert ret.status_code == 200
    assert ret.json()["status"] == "pending_return"
    acc = client.post(f"/api/admin/borrows/{borrow['id']}/accept-return", headers=admin, json={"note": "ok"})
    assert acc.status_code == 200
    req = client.post(f"/api/borrows/{borrow['id']}/deposit/refund-request", headers=headers)
    assert req.status_code == 200
    conf = client.post(f"/api/admin/deposits/{req.json()['id']}/refund-confirm", headers=admin)
    assert conf.json()["status"] == "refunded"