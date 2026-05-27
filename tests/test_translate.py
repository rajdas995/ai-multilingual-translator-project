from unittest.mock import patch


MOCK_RESULT = {
    "translated_text": "Bonjour le monde",
    "detected_language": None,
    "source_language": "en",
    "char_count": 11
}


def test_translate_without_token(client):
    response = client.post("/translate", json={
        "text": "Hello world",
        "source_language": "en",
        "target_language": "fr"
    })
    assert response.status_code == 401


def test_translate_success(client, auth_headers):
    with patch("app.routes.translate.translate_text", return_value=MOCK_RESULT):
        response = client.post("/translate", json={
            "text": "Hello world",
            "source_language": "en",
            "target_language": "fr"
        }, headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["translated_text"] == "Bonjour le monde"
    assert data["source_language"] == "en"
    assert data["target_language"] == "fr"


def test_translate_empty_text(client, auth_headers):
    with patch("app.routes.translate.translate_text", side_effect=ValueError("Text cannot be empty")):
        response = client.post("/translate", json={
            "text": "",
            "source_language": "en",
            "target_language": "fr"
        }, headers=auth_headers)
    assert response.status_code == 400


def test_translate_missing_target(client, auth_headers):
    response = client.post("/translate", json={
        "text": "Hello",
        "source_language": "en"
    }, headers=auth_headers)
    assert response.status_code == 400
    assert "target language" in response.get_json()["error"].lower()


def test_batch_translate_success(client, auth_headers):
    with patch("app.routes.translate.translate_text", return_value=MOCK_RESULT):
        response = client.post("/translate/batch", json={
            "items": [
                {"text": "Hello", "source_language": "en", "target_language": "fr"},
                {"text": "Good morning", "source_language": "en", "target_language": "fr"}
            ]
        }, headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 2
    assert data["successful"] == 2


def test_batch_translate_exceeds_limit(client, auth_headers):
    items = [
        {"text": f"Text {i}", "source_language": "en", "target_language": "fr"}
        for i in range(11)
    ]
    response = client.post("/translate/batch", json={"items": items}, headers=auth_headers)
    assert response.status_code == 400
    assert "10" in response.get_json()["error"]


def test_languages_endpoint(client):
    with patch("app.routes.translate.available_pairs", return_value={("en", "fr")}):
        response = client.get("/languages")
    assert response.status_code == 200
    data = response.get_json()
    assert "available_pairs" in data
