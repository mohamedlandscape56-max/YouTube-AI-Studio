from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ideas_are_labeled_as_brainstorming_not_live_trends():
    response = client.post(
        "/api/v1/content/ideas",
        json={"topic": "AI video editing", "language": "en", "count": 3},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["ideas"]) == 3
    assert data["source_type"] == "template_brainstorm"
    assert data["live_trend_data"] is False


def test_script_draft_supports_arabic_shorts():
    response = client.post(
        "/api/v1/content/script",
        json={"topic": "أدوات الذكاء الاصطناعي", "language": "ar", "format": "shorts"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["format"] == "shorts"
    assert data["source_type"] == "template_draft"
    assert len(data["sections"]) >= 3


def test_metadata_returns_titles_description_and_keywords():
    response = client.post(
        "/api/v1/content/metadata",
        json={"topic": "Creator tools", "language": "en", "keywords": ["workflow"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["title_options"]) >= 2
    assert data["description"]
    assert "workflow" in data["keywords"]


def test_ideas_reject_invalid_count():
    response = client.post(
        "/api/v1/content/ideas",
        json={"topic": "AI", "language": "en", "count": 99},
    )
    assert response.status_code == 422
