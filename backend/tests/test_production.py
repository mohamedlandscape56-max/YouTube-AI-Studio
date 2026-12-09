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


def test_social_status_is_honest_when_credentials_are_missing(monkeypatch):
    for key in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "INSTAGRAM_APP_ID", "INSTAGRAM_APP_SECRET", "PUBLIC_BASE_URL"):
        monkeypatch.delenv(key, raising=False)
    response = client.get("/api/v1/social/status")
    assert response.status_code == 200
    body = response.json()
    assert body["publishing_enabled"] is False
    assert body["approval_required"] is True
    assert body["tiktok"]["credentials_configured"] is False
    assert body["instagram"]["credentials_configured"] is False
    assert body["tiktok"]["oauth_implemented"] is True
    assert body["instagram"]["oauth_implemented"] is True
    assert body["instagram"]["required_scope"] == "instagram_business_content_publish"


def test_social_status_reports_configured_credentials_without_exposing_them(monkeypatch):
    monkeypatch.setenv("TIKTOK_CLIENT_KEY", "test-client-key")
    monkeypatch.setenv("TIKTOK_CLIENT_SECRET", "do-not-return-this")
    monkeypatch.setenv("INSTAGRAM_APP_ID", "test-app-id")
    monkeypatch.setenv("INSTAGRAM_APP_SECRET", "do-not-return-this-either")
    monkeypatch.setenv("PUBLIC_BASE_URL", "https://studio.example")
    body = client.get("/api/v1/social/status").json()
    assert body["tiktok"]["credentials_configured"] is True
    assert body["instagram"]["credentials_configured"] is True
    assert body["tiktok"]["redirect_uri"] == "https://studio.example/api/v1/social/tiktok/callback"
    assert body["instagram"]["redirect_uri"] == "https://studio.example/api/v1/social/instagram/callback"
    assert "do-not-return-this" not in str(body)


def test_social_oauth_state_is_one_time_and_provider_bound(monkeypatch, tmp_path):
    from app import social_oauth
    monkeypatch.setenv("SOCIAL_OAUTH_STATE_SECRET", "x" * 48)
    monkeypatch.setenv("SOCIAL_TOKEN_DB_PATH", str(tmp_path / "tokens.db"))
    state = social_oauth.create_state("tiktok")
    assert social_oauth.consume_state(state, "instagram") is False
    assert social_oauth.consume_state(state, "tiktok") is True
    assert social_oauth.consume_state(state, "tiktok") is False


def test_social_tokens_are_encrypted_at_rest(monkeypatch, tmp_path):
    from app import social_oauth
    from cryptography.fernet import Fernet
    monkeypatch.setenv("SOCIAL_TOKEN_DB_PATH", str(tmp_path / "tokens.db"))
    monkeypatch.setenv("SOCIAL_TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode())
    social_oauth.save_tokens("tiktok", {"access_token": "secret-token-value"})
    with social_oauth._connect() as db:
        raw = db.execute("SELECT encrypted_payload FROM social_tokens WHERE provider='tiktok'").fetchone()[0]
    assert b"secret-token-value" not in raw
    assert social_oauth.connected_providers() == ["tiktok"]


def test_social_redirect_uri_uses_render_external_url_when_public_base_is_not_set(monkeypatch):
    from app.main import _social_redirect_uri
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://youtube-ai-studio-example.onrender.com/")
    assert _social_redirect_uri("tiktok") == "https://youtube-ai-studio-example.onrender.com/api/v1/social/tiktok/callback"


def test_social_redirect_uri_uses_render_hostname_fallback(monkeypatch):
    from app.main import _social_redirect_uri
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "youtube-ai-studio-example.onrender.com")
    assert _social_redirect_uri("tiktok") == "https://youtube-ai-studio-example.onrender.com/api/v1/social/tiktok/callback"
