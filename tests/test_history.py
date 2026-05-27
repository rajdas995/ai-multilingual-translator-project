from unittest.mock import patch
from app.database import db
from app.models.translation import Translation


MOCK_RESULT = {
    "translated_text": "Bonjour",
    "detected_language": None,
    "source_language": "en",
    "char_count": 5
}


def create_translation(client, auth_headers):
    with patch("app.routes.translate.translate_text", return_value=MOCK_RESULT):
        client.post("/translate", json={
            "text": "Hello",
            "source_language": "en",
            "target_language": "fr"
        }, headers=auth_headers)


def test_history_requires_login(client):
    response = client.get("/history")
    assert response.status_code == 401


def test_history_empty(client, auth_headers):
    response = client.get("/history", headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["translations"] == []


def test_history_shows_translations(client, auth_headers):
    create_translation(client, auth_headers)
    response = client.get("/history", headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["translations"]) == 1
    assert data["translations"][0]["source_text"] == "Hello"


def test_get_single_record(client, auth_headers):
    create_translation(client, auth_headers)
    history = client.get("/history", headers=auth_headers).get_json()
    record_id = history["translations"][0]["id"]

    response = client.get(f"/history/{record_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["id"] == record_id


def test_get_record_not_found(client, auth_headers):
    response = client.get("/history/9999", headers=auth_headers)
    assert response.status_code == 404


def test_delete_record(client, auth_headers):
    create_translation(client, auth_headers)
    history = client.get("/history", headers=auth_headers).get_json()
    record_id = history["translations"][0]["id"]

    response = client.delete(f"/history/{record_id}", headers=auth_headers)
    assert response.status_code == 200
    assert "deleted" in response.get_json()["message"].lower()

    response = client.get(f"/history/{record_id}", headers=auth_headers)
    assert response.status_code == 404


def test_cannot_access_other_users_record(client, auth_headers):
    create_translation(client, auth_headers)
    history = client.get("/history", headers=auth_headers).get_json()
    record_id = history["translations"][0]["id"]

    client.post("/register", json={
        "name": "Other User",
        "email": "other@example.com",
        "password": "password123"
    })
    login = client.post("/login", json={
        "email": "other@example.com",
        "password": "password123"
    }).get_json()
    other_headers = {"Authorization": f"Bearer {login['token']}"}

    response = client.get(f"/history/{record_id}", headers=other_headers)
    assert response.status_code == 403
