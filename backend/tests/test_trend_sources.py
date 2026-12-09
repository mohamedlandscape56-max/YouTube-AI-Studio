import pytest

from app.viral.sources.registry import TrendSourceRegistry
from app.viral.sources.unconfigured import UnconfiguredTrendSource


@pytest.mark.asyncio
async def test_unconfigured_provider_is_not_live_and_returns_no_observations():
    source = UnconfiguredTrendSource()
    registry = TrendSourceRegistry()
    registry.register(source)

    assert registry.list_sources() == [{
        "name": "live_trend_provider",
        "live": False,
        "status": "adapter_not_connected",
    }]
    assert await registry.search("topic", "en", "global") == []
