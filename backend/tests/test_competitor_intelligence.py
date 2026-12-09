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


def test_competitor_recent_videos_endpoint_returns_comparable_public_metrics(monkeypatch):
    class FakeYouTubeSource:
        is_live = True
        source_name = "youtube_data_api"

        async def get_recent_channel_videos(self, channel_id, max_results):
            return {
                "channel_id": channel_id,
                "channel_title": "Sample channel",
                "video_count": 1,
                "average_views": 1500,
                "median_views": 1500,
                "videos": [{
                    "video_id": "video123",
                    "title": "Sample video",
                    "views": 1500,
                    "likes": 100,
                    "comments": 20,
                    "engagement_rate_percent": 8.0,
                    "url": "https://www.youtube.com/watch?v=video123",
                }],
            }

    monkeypatch.setattr(main, "youtube_source", FakeYouTubeSource())
    response = client.post(
        "/api/v1/competitors/videos",
        json={"channel_ids": ["UC1234567890123456789012"], "max_videos_per_channel": 5},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["channels"][0]["average_views"] == 1500
    assert body["channels"][0]["videos"][0]["engagement_rate_percent"] == 8.0
    assert "view velocity" in body["comparison_notes"][2]


def test_competitor_recent_videos_rejects_invalid_channel_count():
    response = client.post(
        "/api/v1/competitors/videos",
        json={"channel_ids": [], "max_videos_per_channel": 50},
    )
    assert response.status_code == 422
