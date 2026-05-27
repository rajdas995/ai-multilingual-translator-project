def test_register_success(client):
    response = client.post("/register", json={
        "name": "Demo Name",
        "email": "example@email.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data["user"]["email"] == "example@email.com"
    assert data["user"]["name"] == "Demo Name"


def test_register_duplicate_email(client):
    client.post("/register", json={
        "name": "Demo Name",
        "email": "example@email.com",
        "password": "password123"
    })
    response = client.post("/register", json={
        "name": "Another Person",
        "email": "example@email.com",
        "password": "password123"
    })
    assert response.status_code == 400
    assert "already registered" in response.get_json()["error"]


def test_register_missing_fields(client):
    response = client.post("/register", json={"email": "test@example.com"})
    assert response.status_code == 400


def test_register_short_password(client):
    response = client.post("/register", json={
        "name": "Test",
        "email": "test@example.com",
        "password": "123"
    })
    assert response.status_code == 400
    assert "6 characters" in response.get_json()["error"]


def test_login_success(client):
    client.post("/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })
    response = client.post("/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "token" in response.get_json()


def test_login_wrong_password(client):
    client.post("/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })
    response = client.post("/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post("/login", json={
        "email": "nobody@example.com",
        "password": "password123"
    })
    assert response.status_code == 401
