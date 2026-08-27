def register(client, email="alice@example.com", password="supersecret123", org="Alice Co"):
    return client.post("/api/v1/auth/register", json={
        "email": email,
        "password": password,
        "full_name": "Alice Example",
        "organization_name": org,
    })


def test_register_creates_user_and_organization(client):
    response = register(client)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_register_duplicate_email_is_rejected(client):
    register(client, email="dupe@example.com")
    response = register(client, email="dupe@example.com")
    assert response.status_code == 400


def test_login_with_correct_credentials(client):
    register(client, email="bob@example.com", password="correct-horse-1")
    response = client.post("/api/v1/auth/login", json={
        "email": "bob@example.com",
        "password": "correct-horse-1",
    })
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_with_wrong_password_is_rejected(client):
    register(client, email="carol@example.com", password="correct-horse-2")
    response = client.post("/api/v1/auth/login", json={
        "email": "carol@example.com",
        "password": "wrong-password",
    })
    assert response.status_code == 401


def test_me_requires_authentication(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code in (401, 403)


def test_me_returns_current_user(client):
    token = register(client, email="dave@example.com").json()["access_token"]
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == "dave@example.com"
