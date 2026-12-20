import pytest

USER = {"email": "a@example.com", "password": "password123"}


def test_register_success(client):
    response = client.post("/auth/register", json=USER)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "a@example.com"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_email(client):
    client.post("/auth/register", json=USER)
    response = client.post("/auth/register", json=USER)
    assert response.status_code == 409
    response = client.post(
        "/auth/register", json={"email": "A@Example.com", "password": "password123"}
    )
    assert response.status_code == 409


def test_register_short_password(client):
    response = client.post(
        "/auth/register", json={"email": "a@example.com", "password": "short"}
    )
    assert response.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json=USER)
    response = client.post(
        "/auth/login", data={"username": USER["email"], "password": USER["password"]}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


@pytest.mark.parametrize(
    "email, password",
    [("a@example.com", "wrongpassword"), ("nobody@example.com", "password123")],
)
def test_login_fails_with_bad_credentials(client, email, password):
    client.post("/auth/register", json=USER)
    response = client.post(
        "/auth/login", data={"username": email, "password": password}
    )
    assert response.status_code == 401


def test_tasks_require_token(client):
    assert client.get("/tasks").status_code == 401


def test_tasks_reject_invalid_token(client):
    response = client.get(
        "/tasks", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert response.status_code == 401
