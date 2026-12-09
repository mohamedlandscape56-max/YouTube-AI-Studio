from datetime import datetime, timezone

from app.viral.sources.youtube_data import YouTubeDataAPISource


def test_youtube_adapter_is_not_live_without_api_key(monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    assert YouTubeDataAPISource().is_live is False


def test_youtube_adapter_maps_real_statistics_with_source_links():
    collected = datetime(2026, 12, 9, tzinfo=timezone.utc)
    observations = YouTubeDataAPISource.to_observations(
        query="sample topic",
        language="en",
        region="global",
        collected_at=collected,
        video_items=[
            {
                "id": "abc123",
                "snippet": {"publishedAt": "2026-12-08T10:00:00Z"},
                "statistics": {
                    "viewCount": "1200",
                    "likeCount": "90",
                    "commentCount": "12",
                },
            },
            {
                "id": "missing-stats",
                "snippet": {"publishedAt": "2026-12-08T11:00:00Z"},
                "statistics": {"viewCount": "50"},
            },
            {"id": "bad-date", "snippet": {"publishedAt": "not-a-date"}},
        ],
    )

    assert len(observations) == 4
    assert observations[0].metric_name == "viewCount"
    assert observations[0].metric_value == 1200
    assert observations[0].source_url.endswith("v=abc123")
    assert observations[0].collected_at == collected
