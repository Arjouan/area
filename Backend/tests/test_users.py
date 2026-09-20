from sqlalchemy.orm import Session


def test_create_user(client):
    payload = {
        "email": "alice@example.com",
        "username": "alice",
        "password": "secret",
        "is_active": True
    }
    resp = client.post("/users", json=payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["email"] == payload["email"]
    assert data["username"] == payload["username"]
    assert data["is_active"] is True


def test_user_crud_flow(client):
    # create
    resp = client.post("/users", json={"email":"bob@example.com","username":"bob","password":"secret","is_active":True})
    assert resp.status_code == 200
    user_id = resp.json()["id"]
    # login to get token
    login = client.post("/auth/login", json={"email":"bob@example.com","password":"secret"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # list
    lst = client.get("/users", headers=headers)
    assert lst.status_code == 200
    assert any(u["id"] == user_id for u in lst.json())
    # get by id
    get_resp = client.get(f"/users/{user_id}", headers=headers)
    assert get_resp.status_code == 200
    # update
    upd = client.put(f"/users/{user_id}", json={"email":"bob2@example.com","username":"bob2","password":"secret","is_active":True}, headers=headers)
    assert upd.status_code == 200
    assert upd.json()["email"] == "bob2@example.com"
    # delete
    dele = client.delete(f"/users/{user_id}", headers=headers)
    assert dele.status_code == 200
    # confirm gone
    gone = client.get(f"/users/{user_id}", headers=headers)
    assert gone.status_code == 404
