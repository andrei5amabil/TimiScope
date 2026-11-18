from fastapi.testclient import TestClient

from app.routers.deps import LOGIN_MAX_ATTEMPTS


def test_register_login_and_me_flow(client: TestClient) -> None:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alice@Example.com",
            "username": "Alice_Dev",
            "password": "StrongPassword123",
        },
    )
    assert reg.status_code == 201
    body = reg.json()
    assert body["email"] == "alice@example.com"
    assert body["username"] == "alice_dev"

    dup = client.post(
        "/api/v1/auth/register",
        json={
            "email": "other@example.com",
            "username": "ALICE_DEV",
            "password": "StrongPassword123",
        },
    )
    assert dup.status_code == 409

    login = client.post(
        "/api/v1/auth/login",
        data={"username": "Alice_Dev", "password": "StrongPassword123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    assert client.get("/api/v1/auth/me").status_code == 401
    me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me.status_code == 200
    assert me.json()["username"] == "alice_dev"


def test_login_rate_limit(client: TestClient) -> None:
    for _ in range(LOGIN_MAX_ATTEMPTS):
        res = client.post(
            "/api/v1/auth/login",
            data={"username": "nobody", "password": "wrongpassword"},
        )
        assert res.status_code == 401

    blocked = client.post(
        "/api/v1/auth/login",
        data={"username": "nobody", "password": "wrongpassword"},
    )
    assert blocked.status_code == 429
