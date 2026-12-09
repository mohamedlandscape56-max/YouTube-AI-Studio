"""Placeholder provider; intentionally returns no fabricated trend data."""
from app.viral.sources.base import TrendObservation


class UnconfiguredTrendSource:
    source_name = "live_trend_provider"
    is_live = False

    async def search(self, query: str, language: str, region: str) -> list[TrendObservation]:
        return []
