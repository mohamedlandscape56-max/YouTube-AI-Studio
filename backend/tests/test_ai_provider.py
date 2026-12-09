from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ai_provider_is_optional_and_reports_unconfigured(monkeypatch):
    monkeypatch.delenv("AI_BASE_URL", raising=False)
    monkeypatch.delenv("AI_MODEL", raising=False)
    response = client.get("/api/v1/ai/status")
    assert response.status_code == 200
    assert response.json()["configured"] is False


def test_ai_draft_returns_clear_setup_error_when_provider_missing(monkeypatch):
    monkeypatch.delenv("AI_BASE_URL", raising=False)
    monkeypatch.delenv("AI_MODEL", raising=False)
    response = client.post(
        "/api/v1/content/ai-draft",
        json={"task": "script", "topic": "AI video tools", "language": "en"},
    )
    assert response.status_code == 503
    assert "AI_BASE_URL" in response.json()["detail"]


def test_ai_draft_validates_task():
    response = client.post(
        "/api/v1/content/ai-draft",
        json={"task": "make_viral", "topic": "AI video tools"},
    )
    assert response.status_code == 422
