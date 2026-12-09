import pytest
from fastapi.testclient import TestClient

import app.main as main

client = TestClient(main.app)


def test_strategy_agent_requires_configured_ai_provider(monkeypatch):
    monkeypatch.delenv("AI_BASE_URL", raising=False)
    monkeypatch.delenv("AI_MODEL", raising=False)
    response = client.post("/api/v1/strategy/create", json={"topic": "AI video storytelling"})
    assert response.status_code == 503
    assert "AI_BASE_URL" in response.json()["detail"]


def test_strategy_agent_returns_complete_ai_strategy(monkeypatch):
    async def fake_generate_text(system_prompt, user_prompt):
        assert "three title options" in system_prompt
        assert "Do not promise views" in system_prompt
        assert "AI video storytelling" in user_prompt
        return "## Strategic positioning\nA practical educational video plan."

    monkeypatch.setattr(main, "generate_text", fake_generate_text)
    response = client.post("/api/v1/strategy/create", json={
        "topic": "AI video storytelling",
        "language": "en",
        "format": "both",
        "audience": "beginner creators",
        "goal": "education",
        "duration_minutes": 10,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["source_type"] == "configured_external_ai_provider"
    assert body["evidence_verified_by_platform"] is False
    assert "not verified market research" in body["notice"]
    assert "Strategic positioning" in body["strategy"]


def test_strategy_agent_validates_request_fields():
    response = client.post("/api/v1/strategy/create", json={
        "topic": "x",
        "language": "fr",
        "format": "vertical",
        "goal": "guaranteed_viral",
        "duration_minutes": 100,
    })
    assert response.status_code == 422
