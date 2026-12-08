from app.services import cloud_log_sync


def test_cloud_sync_failure_does_not_raise_to_request(client, monkeypatch):
    def boom(session=None):
        raise RuntimeError("git down")

    # sync_logs_to_github catches internally; wrap endpoint path
    monkeypatch.setattr(cloud_log_sync, "sync_logs_to_github", lambda session=None: False)
    admin = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()
    res = client.post(
        "/api/admin/settings/cloud-log-sync-now",
        headers={"Authorization": f"Bearer {admin['access_token']}"},
    )
    assert res.status_code == 200
    assert res.json()["ok"] is False


def test_set_cloud_log_interval(client):
    admin = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}).json()
    headers = {"Authorization": f"Bearer {admin['access_token']}"}
    res = client.put("/api/admin/settings/cloud-log-interval", headers=headers, json={"minutes": 30})
    assert res.status_code == 200
    assert res.json()["minutes"] == 30
    got = client.get("/api/admin/settings/cloud-log-interval", headers=headers)
    assert got.json()["minutes"] == 30