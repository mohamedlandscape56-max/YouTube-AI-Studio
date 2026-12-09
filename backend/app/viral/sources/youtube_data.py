"""YouTube Data API v3 adapter using a server-side API key.

The API key is read from YOUTUBE_API_KEY and must never be committed.
"""
import os
from datetime import datetime, timezone
from typing import Any

import httpx

from app.viral.sources.base import TrendObservation


class YouTubeDataAPIError(RuntimeError):
    """Sanitized provider error; never contains request credentials."""


class YouTubeDataAPISource:
    source_name = "youtube_data_api"
    base_url = "https://www.googleapis.com/youtube/v3"

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key if api_key is not None else os.getenv("YOUTUBE_API_KEY")

    @property
    def is_live(self) -> bool:
        return bool(self._api_key)

    async def search(
        self, query: str, language: str, region: str
    ) -> list[TrendObservation]:
        if not self._api_key:
            return []

        search_params: dict[str, Any] = {
            "key": self._api_key,
            "part": "snippet",
            "q": query,
            "type": "video",
            "order": "date",
            "maxResults": 25,
            "relevanceLanguage": language,
            "safeSearch": "moderate",
        }
        if region.lower() != "global":
            search_params["regionCode"] = region.upper()

        timeout = httpx.Timeout(20.0, connect=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            search_response = await self._get(client, "search", search_params)
            video_ids = [
                item.get("id", {}).get("videoId")
                for item in search_response.get("items", [])
                if item.get("id", {}).get("videoId")
            ]
            if not video_ids:
                return []

            stats_response = await self._get(
                client,
                "videos",
                {
                    "key": self._api_key,
                    "part": "snippet,statistics",
                    "id": ",".join(video_ids),
                    "maxResults": 50,
                },
            )

        return self.to_observations(
            query=query,
            language=language,
            region=region,
            video_items=stats_response.get("items", []),
            collected_at=datetime.now(timezone.utc),
        )

    async def _get(
        self, client: httpx.AsyncClient, resource: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        try:
            response = await client.get(f"{self.base_url}/{resource}", params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 403:
                raise YouTubeDataAPIError(
                    "YouTube API access was denied. Check API enablement, key restrictions, and quota."
                ) from None
            raise YouTubeDataAPIError(
                f"YouTube API returned HTTP {status}."
            ) from None
        except (httpx.TimeoutException, httpx.RequestError):
            raise YouTubeDataAPIError(
                "YouTube API could not be reached. Retry later."
            ) from None
        except ValueError:
            raise YouTubeDataAPIError(
                "YouTube API returned an invalid response."
            ) from None

    async def get_channels(self, channel_ids: list[str]) -> list[dict[str, Any]]:
        """Fetch public channel metadata and statistics for competitor comparison."""
        if not self._api_key:
            raise YouTubeDataAPIError("YouTube source is not configured.")
        timeout = httpx.Timeout(20.0, connect=10.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            payload = await self._get(
                client,
                "channels",
                {
                    "key": self._api_key,
                    "part": "snippet,statistics",
                    "id": ",".join(channel_ids),
                    "maxResults": min(len(channel_ids), 50),
                },
            )
        results: list[dict[str, Any]] = []
        for item in payload.get("items", []):
            snippet = item.get("snippet") or {}
            stats = item.get("statistics") or {}
            def optional_int(value: Any) -> int | None:
                try:
                    return int(value) if value is not None else None
                except (TypeError, ValueError):
                    return None
            results.append({
                "channel_id": item.get("id"),
                "title": snippet.get("title"),
                "description": snippet.get("description"),
                "published_at": snippet.get("publishedAt"),
                "country": snippet.get("country"),
                "subscriber_count": optional_int(stats.get("subscriberCount")),
                "view_count": optional_int(stats.get("viewCount")),
                "video_count": optional_int(stats.get("videoCount")),
                "hidden_subscriber_count": bool(stats.get("hiddenSubscriberCount", False)),
                "channel_url": f"https://www.youtube.com/channel/{item.get('id')}",
            })
        return results

    @staticmethod
    def to_observations(
        query: str,
        language: str,
        region: str,
        video_items: list[dict[str, Any]],
        collected_at: datetime,
    ) -> list[TrendObservation]:
        observations: list[TrendObservation] = []
        for item in video_items:
            video_id = item.get("id")
            snippet = item.get("snippet") or {}
            statistics = item.get("statistics") or {}
            published_at = snippet.get("publishedAt")
            if not video_id or not published_at:
                continue
            try:
                observed_at = datetime.fromisoformat(
                    published_at.replace("Z", "+00:00")
                )
            except (TypeError, ValueError):
                continue

            video_url = f"https://www.youtube.com/watch?v={video_id}"
            for metric in ("viewCount", "likeCount", "commentCount"):
                raw_value = statistics.get(metric)
                if raw_value is None:
                    continue
                try:
                    metric_value = float(raw_value)
                except (TypeError, ValueError):
                    continue
                observations.append(
                    TrendObservation(
                        topic=query,
                        language=language,
                        region=region,
                        source_name=YouTubeDataAPISource.source_name,
                        source_url=video_url,
                        collected_at=collected_at,
                        observed_at=observed_at,
                        metric_name=metric,
                        metric_value=metric_value,
                    )
                )
        return observations
