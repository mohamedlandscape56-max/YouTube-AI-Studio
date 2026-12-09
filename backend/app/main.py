from fastapi import FastAPI

from app.viral.schemas import TrendScoreRequest, TrendScoreResponse
from app.viral.scoring import score_trend

app = FastAPI(
    title="YouTube AI Studio API",
    description="Bilingual YouTube trend intelligence and video production API.",
    version="0.2.0",
)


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
