def _admin_headers(client):
    login = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_and_lookup_barcode(client):
    headers = _admin_headers(client)
    created = client.post(
        "/api/materials",
        headers=headers,
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874348",
        },
    )
    assert created.status_code == 201
    assert created.json()["barcode"] == "2DAreaCameraMV-CH120-10GCDA9874348"

    found = client.get("/api/materials/by-barcode/2DAreaCameraMV-CH120-10GCDA9874348")
    assert found.status_code == 200
    assert found.json()["serial_number"] == "DA9874348"


def test_lookup_is_exact_match_only(client):
    headers = _admin_headers(client)
    client.post(
        "/api/materials",
        headers=headers,
        json={
            "product_type": "2DAreaCamera",
            "product_name": "MV-CH120-10GC",
            "serial_number": "DA9874350",
        },
    )
    res = client.get("/api/materials/by-barcode/2DAreaCamera+MV-CH120-10GC+DA9874350")
    assert res.status_code == 404