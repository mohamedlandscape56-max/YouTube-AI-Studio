from fastapi.testclient import TestClient

import app.main as main

client = TestClient(main.app)


def test_competitor_analysis_requires_configured_youtube_source(monkeypatch):
    monkeypatch.setattr(main.youtube_source, "_api_key", None)
    response = client.post(
        "/api/v1/competitors/analyze",
        json={"channel_ids": ["UC1234567890123456789012", "UCabcdefghijklmnopqrstuv"]},
    )
    assert response.status_code == 503


def test_competitor_analysis_rejects_duplicate_or_invalid_ids():
    duplicate = client.post(
        "/api/v1/competitors/analyze",
        json={"channel_ids": ["UC1234567890123456789012", "UC1234567890123456789012"]},
    )
    invalid = client.post(
        "/api/v1/competitors/analyze",
        json={"channel_ids": ["not-a-channel-id", "UCabcdefghijklmnopqrstuv"]},
    )
    assert duplicate.status_code == 422
    assert invalid.status_code == 422


def test_competitor_analysis_returns_public_metrics_and_missing_ids(monkeypatch):
    class FakeYouTubeSource:
        is_live = True
        source_name = "youtube_data_api"

        async def get_channels(self, channel_ids):
            return [{
                "channel_id": channel_ids[0],
                "title": "Example channel",
                "subscriber_count": None,
                "view_count": 1200,
                "video_count": 12,
                "hidden_subscriber_count": True,
                "channel_url": "https://www.youtube.com/channel/" + channel_ids[0],
            }]

    monkeypatch.setattr(main, "youtube_source", FakeYouTubeSource())
    ids = ["UC1234567890123456789012", "UCabcdefghijklmnopqrstuv"]
    response = client.post("/api/v1/competitors/analyze", json={"channel_ids": ids})
    assert response.status_code == 200
    body = response.json()
    assert body["matched_count"] == 1
    assert body["channels"][0]["subscriber_count"] is None
    assert body["missing_channel_ids"] == [ids[1]]
