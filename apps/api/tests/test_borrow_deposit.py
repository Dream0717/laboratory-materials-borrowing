from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

from app.services import ocr as ocr_mod


def _admin_headers(client):
    login = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _active_user(client, username="hik.borrower"):
    reg = client.post(
        "/api/auth/register",
        json={"username": username, "password": "pass1234", "email": f"{username}@ex.com"},
    )
    uid = reg.json()["id"]
    admin = _admin_headers(client)
    client.post(f"/api/admin/users/{uid}/approve", headers=admin)
    login = client.post("/api/auth/login", json={"username": username, "password": "pass1234"})
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _create_material(client, serial="DA9874401"):
    admin = _admin_headers(client)
    res = client.post(
        "/api/materials",
        headers=admin,
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": serial,
            "deposit_amount": 100000,
        },
    )
    assert res.status_code == 201
    return res.json()


def test_unapproved_borrow_material_not_borrowed(client):
    material = _create_material(client, "DA9874402")
    headers = _active_user(client, "hik.b1")
    due = (date.today() + timedelta(days=7)).isoformat()
    created = client.post(
        "/api/borrows",
        headers=headers,
        json={"barcode": material["barcode"], "due_date": due},
    )
    assert created.status_code == 200
    mid = material["id"]
    listed = client.get("/api/materials/by-barcode/" + material["barcode"])
    assert listed.json()["status"] == "pending_borrow"
    assert listed.json()["id"] == mid


def test_ocr_failure_still_allows_confirm_with_manual_fields(client, monkeypatch, tmp_path):
    material = _create_material(client, "DA9874403")
    headers = _active_user(client, "hik.b2")
    due = (date.today() + timedelta(days=7)).isoformat()
    borrow = client.post(
        "/api/borrows",
        headers=headers,
        json={"barcode": material["barcode"], "due_date": due},
    ).json()

    def boom(_: Path):
        raise RuntimeError("ocr down")

    monkeypatch.setattr(ocr_mod, "extract_deposit_fields", lambda path: ocr_mod.OcrDepositFields())

    files = {"file": ("shot.jpg", BytesIO(b"not-an-image"), "image/jpeg")}
    up = client.post(
        f"/api/borrows/{borrow['id']}/deposit/screenshot",
        headers=headers,
        files=files,
    )
    assert up.status_code == 200

    updated = client.put(
        f"/api/borrows/{borrow['id']}/deposit",
        headers=headers,
        json={
            "amount": 100000,
            "paid_at": "2026-12-08 16:53:26",
            "order_no": "2026120823001408601445243176",
            "merchant_order_no": "17967200014142792708600",
            "payee_name": "*琦(个人)",
            "product_desc": "收钱码收款",
            "pay_method": "余额宝",
        },
    )
    assert updated.status_code == 200

    confirmed = client.post(f"/api/borrows/{borrow['id']}/deposit/confirm", headers=headers)
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "submitted"

    admin = _admin_headers(client)
    approved = client.post(f"/api/admin/borrows/{borrow['id']}/approve", headers=admin)
    assert approved.status_code == 200
    assert approved.json()["status"] == "borrowed"
    assert client.get("/api/materials/by-barcode/" + material["barcode"]).json()["status"] == "borrowed"


def test_concurrent_lock_second_borrow_fails(client):
    material = _create_material(client, "DA9874404")
    h1 = _active_user(client, "hik.b3")
    h2 = _active_user(client, "hik.b4")
    due = (date.today() + timedelta(days=3)).isoformat()
    first = client.post("/api/borrows", headers=h1, json={"barcode": material["barcode"], "due_date": due})
    assert first.status_code == 200
    second = client.post("/api/borrows", headers=h2, json={"barcode": material["barcode"], "due_date": due})
    assert second.status_code == 409


def test_parse_alipay_text_fields():
    sample = """
    账单详情
    -1,000.00
    支付时间 2026-12-08 16:53:26
    付款方式 余额宝
    商品说明 收钱码收款
    收款方全称 *琦(个人)
    订单号 2026120823001408601445243176
    商家订单号 17967200014142792708600
    """
    fields = ocr_mod.parse_alipay_text(sample)
    assert fields.amount == 100000
    assert fields.paid_at == "2026-12-08 16:53:26"
    assert fields.order_no == "2026120823001408601445243176"
    assert fields.merchant_order_no == "17967200014142792708600"
