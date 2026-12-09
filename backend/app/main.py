from fastapi import FastAPI

from app.viral.schemas import TrendScoreRequest, TrendScoreResponse
from app.viral.scoring import score_trend
from app.viral.sources.registry import TrendSourceRegistry
from app.viral.sources.unconfigured import UnconfiguredTrendSource

app = FastAPI(
    title="YouTube AI Studio API",
    description="Bilingual YouTube trend intelligence and video production API.",
    version="0.3.0",
)

trend_sources = TrendSourceRegistry()
trend_sources.register(UnconfiguredTrendSource())


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    return {
        "name": "YouTube AI Studio API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/trends/sources", tags=["viral-intelligence"])
async def list_trend_sources() -> dict:
    """Report configured trend sources and whether they provide live data."""
    sources = trend_sources.list_sources()
    return {
        "sources": sources,
        "live_data_available": any(source["live"] for source in sources),
        "notice": "No live trend provider is connected yet; no trend data is fabricated.",
    }


@app.post(
    "/api/v1/trends/score",
    response_model=TrendScoreResponse,
    tags=["viral-intelligence"],
    summary="Score a trend candidate",
)
async def calculate_trend_score(payload: TrendScoreRequest) -> dict:
    """Calculate an explainable opportunity score from normalized indicators."""
    result = score_trend(payload.signals.to_domain())
    return {
        "topic": payload.topic,
        "language": payload.language,
        "region": payload.region,
        "format": payload.format,
        **result,
    }
