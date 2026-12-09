"""Registry for available trend providers."""
from app.viral.sources.base import TrendSource


class TrendSourceRegistry:
    def __init__(self) -> None:
        self._sources: dict[str, TrendSource] = {}

    def register(self, source: TrendSource) -> None:
        self._sources[source.source_name] = source

    def list_sources(self) -> list[dict[str, str | bool]]:
        return [
            {
                "name": source.source_name,
                "live": source.is_live,
                "status": "connected" if source.is_live else "adapter_not_connected",
            }
            for source in self._sources.values()
        ]

    async def search(self, query: str, language: str, region: str):
        observations = []
        for source in self._sources.values():
            if source.is_live:
                observations.extend(await source.search(query, language, region))
        return observations
