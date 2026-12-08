def test_guest_cannot_post_feedback(client):
    res = client.post("/api/feedback", json={"body": "希望增加导出"})
    assert res.status_code == 401


def test_user_can_post_feedback(client):
    client.post(
        "/api/auth/register",
        json={"username": "hik.fb", "password": "pass1234", "email": "fb@ex.com"},
    )
    admin = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()
    users = client.get(
        "/api/admin/users",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    ).json()
    uid = next(u["id"] for u in users if u["username"] == "hik.fb")
    client.post(
        f"/api/admin/users/{uid}/approve",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    token = client.post("/api/auth/login", json={"username": "hik.fb", "password": "pass1234"}).json()[
        "access_token"
    ]
    res = client.post(
        "/api/feedback",
        headers={"Authorization": f"Bearer {token}"},
        json={"body": "界面再简洁一点"},
    )
    assert res.status_code == 201
    assert res.json()["body"] == "界面再简洁一点"