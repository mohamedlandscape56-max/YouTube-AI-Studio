from datetime import datetime, timezone, timedelta

from fastapi.testclient import TestClient

import app.main as main
from app.viral.sources.base import TrendObservation

client = TestClient(main.app)


def _observations(topic):
    now = datetime.now(timezone.utc)
    rows = []
    for index, views in enumerate((1000, 2000, 3000)):
        url = f"https://www.youtube.com/watch?v=sample{index}"
        published = now - timedelta(days=index + 1)
        for metric, value in (("viewCount", views), ("likeCount", 100), ("commentCount", 10)):
            rows.append(TrendObservation(
                topic=topic, language="ar", region="global",
                source_name="youtube_data_api", source_url=url,
                collected_at=now, observed_at=published,
                metric_name=metric, metric_value=value,
            ))
    return rows


def test_opportunity_finder_requires_live_youtube_source(monkeypatch):
    monkeypatch.setattr(main.youtube_source, "_api_key", None)
    response = client.post("/api/v1/opportunities/analyze", json={"topics": ["تقنية"]})
    assert response.status_code == 503


def test_opportunity_finder_ranks_topics_with_sources_and_limits(monkeypatch):
    class FakeSource:
        is_live = True
        source_name = "youtube_data_api"

        async def search(self, query, language, region):
            return _observations(query)

    monkeypatch.setattr(main, "youtube_source", FakeSource())
    response = client.post("/api/v1/opportunities/analyze", json={
        "topics": ["الذكاء الاصطناعي", "تعلم البرمجة"],
        "language": "ar", "region": "global", "format": "both",
    })
    assert response.status_code == 200
    body = response.json()
    assert len(body["ranked_opportunities"]) == 2
    item = body["ranked_opportunities"][0]
    assert item["metrics"]["videos_sampled"] == 3
    assert item["sources"][0]["url"].startswith("https://www.youtube.com/watch?v=")
    assert "not total competition" in item["metrics"]["competition_proxy"]
    assert "CTR" in body["methodology_notes"][1]


def test_opportunity_finder_rejects_duplicate_topics():
    response = client.post("/api/v1/opportunities/analyze", json={
        "topics": ["AI tools", "ai tools"],
    })
    assert response.status_code == 422
