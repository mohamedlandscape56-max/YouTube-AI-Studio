"""Contracts shared by trend data providers."""
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class TrendObservation:
    topic: str
    language: str
    region: str
    source_name: str
    source_url: str
    collected_at: datetime
    observed_at: datetime
    metric_name: str
    metric_value: float


class TrendSource(Protocol):
    """A provider must return attributable observations, never invented metrics."""

    @property
    def source_name(self) -> str: ...

    @property
    def is_live(self) -> bool: ...

    async def search(self, query: str, language: str, region: str) -> list[TrendObservation]: ...
