from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_studio_page_is_served_in_arabic_and_english():
    response = client.get("/studio")

    assert response.status_code == 200
    assert "YouTube AI Studio" in response.text
    assert "Viral Opportunity Score" in response.text
    assert "العربية" in response.text


def test_root_advertises_studio_route():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["studio"] == "/studio"


def test_trend_score_api_returns_explainable_score():
    response = client.post(
        "/api/v1/trends/score",
        json={
            "topic": "AI video tools",
            "language": "en",
            "region": "global",
            "format": "both",
            "signals": {
                "momentum": 90,
                "engagement": 85,
                "freshness": 80,
                "audience_fit": 90,
                "evidence_quality": 95,
                "competition_saturation": 20,
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["score"] == 87
    assert response.json()["recommendation"] == "high_potential"
