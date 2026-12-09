"""Evidence-based topic opportunity analysis from public YouTube search snapshots."""
from collections import defaultdict
from datetime import datetime, timezone

from app.viral.scoring import TrendSignals, score_trend


def analyze_topic(topic: str, observations: list, language: str, region: str, video_format: str, audience_fit: float = 50) -> dict:
    """Score a topic using only returned public observations; unknown signals stay conservative."""
    videos = defaultdict(dict)
    published = []
    for item in observations:
        videos[item.source_url][item.metric_name] = item.metric_value
        published.append(item.observed_at)

    now = datetime.now(timezone.utc)
    newest = max(published) if published else None
    age_days = max(0, (now - newest).total_seconds() / 86400) if newest else None
    freshness = max(0, min(100, 100 - age_days * 8)) if age_days is not None else 0

    engagement_rates = []
    view_counts = []
    for metrics in videos.values():
        views = metrics.get("viewCount")
        if views is not None:
            view_counts.append(views)
            interactions = metrics.get("likeCount", 0) + metrics.get("commentCount", 0)
            if views > 0 and ("likeCount" in metrics or "commentCount" in metrics):
                engagement_rates.append(interactions / views * 100)

    # This is a search-sample density proxy, not a measurement of total market competition.
    sample_count = len(videos)
    competition_saturation = min(100, sample_count * 4)
    avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else None
    engagement_score = min(100, avg_engagement * 10) if avg_engagement is not None else 0

    # Search results are ordered by publication date, not views over time; do not claim velocity.
    recency_signal = min(100, sample_count * 4) if newest else 0
    evidence_quality = min(100, sample_count * 4) if sample_count else 0
    signals = TrendSignals(
        momentum=recency_signal,
        engagement=engagement_score,
        freshness=freshness,
        audience_fit=audience_fit,
        evidence_quality=evidence_quality,
        competition_saturation=competition_saturation,
    )
    scored = score_trend(signals)
    return {
        "topic": topic,
        "language": language,
        "region": region,
        "format": video_format,
        **scored,
        "metrics": {
            "videos_sampled": sample_count,
            "average_views_in_sample": round(sum(view_counts) / len(view_counts), 1) if view_counts else None,
            "average_engagement_rate_percent": round(avg_engagement, 2) if avg_engagement is not None else None,
            "newest_video_published_at": newest.isoformat() if newest else None,
            "competition_proxy": "Count of videos returned by one date-ordered search (max 25); not total competition or market saturation.",
            "momentum_proxy": "Recent publication/sample presence only. A single snapshot cannot measure view velocity or growth.",
        },
        "sources": [
            {"name": "YouTube Data API v3", "url": url}
            for url in sorted(videos)
        ],
        "collected_at": now.isoformat(),
    }
