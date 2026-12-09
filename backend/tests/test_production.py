from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_production_prepare_builds_scenes_srt_and_vertical_profile():
    response = client.post("/api/v1/production/prepare", json={
        "title": "A short guide",
        "script": "First scene explains the problem.\n\nSecond scene gives a useful solution.",
        "language": "en",
        "format": "shorts",
        "words_per_minute": 120,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["scene_count"] == 2
    assert body["render_profile"]["aspect_ratio"] == "9:16"
    assert body["render_profile"]["resolution"] == "1080x1920"
    assert "00:00:00,000 -->" in body["captions_srt"]
    assert body["local_rendering"]["ready_to_render"] is False
    assert "not a rendered video" in body["notice"]


def test_production_prepare_uses_landscape_profile_for_long_form():
    response = client.post("/api/v1/production/prepare", json={
        "title": "Long form lesson",
        "script": "This is a sufficiently long sample script for testing the production endpoint.",
        "language": "en",
        "format": "long_form",
    })
    assert response.status_code == 200
    assert response.json()["render_profile"]["aspect_ratio"] == "16:9"


def test_production_prepare_validates_short_script():
    response = client.post("/api/v1/production/prepare", json={
        "title": "X",
        "script": "too short",
        "format": "shorts",
    })
    assert response.status_code == 422


def test_render_endpoint_requires_two_to_twelve_scene_images():
    response = client.post(
        "/api/v1/production/render",
        data={"format": "shorts", "captions_srt": ""},
    )
    assert response.status_code == 422


def test_render_endpoint_is_registered_with_multipart_contract():
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/api/v1/production/render"]["post"]
    assert operation["requestBody"]["content"]["multipart/form-data"]


def test_scene_image_endpoint_is_registered_and_validates_prompt():
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/api/v1/production/scene-image"]["post"]
    assert operation["requestBody"]["content"]["application/json"]
    response = client.post("/api/v1/production/scene-image", json={"prompt": "short"})
    assert response.status_code == 422


def test_scene_image_endpoint_rejects_invalid_format():
    response = client.post(
        "/api/v1/production/scene-image",
        json={"prompt": "A cinematic city street at sunset", "format": "square"},
    )
    assert response.status_code == 422


def test_video_provider_reports_unconfigured_without_comfyui(monkeypatch):
    monkeypatch.delenv("COMFYUI_BASE_URL", raising=False)
    monkeypatch.delenv("COMFYUI_WORKFLOW_JSON", raising=False)
    response = client.get("/api/v1/production/video-provider")
    assert response.status_code == 200
    assert response.json()["configured"] is False


def test_scene_video_returns_clear_setup_message_without_provider(monkeypatch):
    monkeypatch.delenv("COMFYUI_BASE_URL", raising=False)
    monkeypatch.delenv("COMFYUI_WORKFLOW_JSON", raising=False)
    response = client.post(
        "/api/v1/production/scene-video",
        json={"prompt": "A cinematic street scene with moving traffic"},
    )
    assert response.status_code == 503
    assert "ComfyUI" in response.json()["detail"]
