from sqlalchemy.orm import Session


def test_login_success(create_user, client, db_session: Session):
    create_user()
    resp = client.post("/auth/login", json={"email": "user@example.com", "password": "secret"})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_password(create_user, client, db_session: Session):
    create_user()
    resp = client.post("/auth/login", json={"email": "user@example.com", "password": "wrong"})
    assert resp.status_code == 401

def test_login_inactive_user(create_user, client, db_session: Session):
    create_user(email="inactive@example.com", username="inactive", is_active=False)
    resp = client.post("/auth/login", json={"email": "inactive@example.com", "password": "secret"})
    assert resp.status_code == 400

def test_protected_users_requires_auth(client):
    resp = client.get("/users")
    assert resp.status_code in (401, 403)

def test_logout_revokes_token(create_user, client, db_session: Session):
    create_user(email="logout@example.com", username="logout")
    login = client.post("/auth/login", json={"email": "logout@example.com", "password": "secret"})
    token = login.json()["access_token"]
    # Access protected endpoint
    users_resp = client.get("/users", headers={"Authorization": f"Bearer {token}"})
    assert users_resp.status_code == 200
    # Logout
    out = client.post("/auth/logout", json={"token": token})
    assert out.status_code == 200
    # Should now be revoked
    users_resp2 = client.get("/users", headers={"Authorization": f"Bearer {token}"})
    assert users_resp2.status_code == 401
