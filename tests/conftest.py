import pytest
from app import create_app
from app.database import db as _db


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_headers(client):
    client.post("/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    })
    response = client.post("/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    token = response.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}
