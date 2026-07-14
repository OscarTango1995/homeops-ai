def test_register_and_login(client):
    register = client.post(
        "/api/v1/auth/register",
        json={"name": "Jane Doe", "email": "jane@example.com", "password": "supersecret123"},
    )
    assert register.status_code == 201
    assert register.json()["email"] == "jane@example.com"

    login = client.post(
        "/api/v1/auth/login",
        data={"username": "jane@example.com", "password": "supersecret123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"name": "Jane Doe", "email": "jane@example.com", "password": "supersecret123"},
    )
    login = client.post(
        "/api/v1/auth/login",
        data={"username": "jane@example.com", "password": "wrongpassword"},
    )
    assert login.status_code == 401


def test_register_duplicate_email(client):
    body = {"name": "Jane Doe", "email": "jane@example.com", "password": "supersecret123"}
    client.post("/api/v1/auth/register", json=body)
    duplicate = client.post("/api/v1/auth/register", json=body)
    assert duplicate.status_code == 409


def test_protected_route_without_token(client):
    response = client.get("/api/v1/homes")
    assert response.status_code == 401


def test_protected_route_with_tampered_token(client):
    response = client.get(
        "/api/v1/homes", headers={"Authorization": "Bearer garbage.token.here"}
    )
    assert response.status_code == 401
