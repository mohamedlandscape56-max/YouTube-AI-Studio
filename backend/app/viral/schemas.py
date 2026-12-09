"""API schemas for the Viral Intelligence Engine."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.viral.scoring import TrendSignals


class TrendScoreRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=240)
    language: Literal["ar", "en"]
    region: str = Field(default="global", min_length=2, max_length=80)
    format: Literal["shorts", "long_form", "both"] = "both"
    signals: TrendSignalsInput


class TrendSignalsInput(BaseModel):
    momentum: float = Field(ge=0, le=100)
    engagement: float = Field(ge=0, le=100)
    freshness: float = Field(ge=0, le=100)
    audience_fit: float = Field(ge=0, le=100)
    evidence_quality: float = Field(ge=0, le=100)
    competition_saturation: float = Field(ge=0, le=100)

    def to_domain(self) -> TrendSignals:
        return TrendSignals(**self.model_dump())


class TrendScoreResponse(BaseModel):
    topic: str
    language: Literal["ar", "en"]
    region: str
    format: Literal["shorts", "long_form", "both"]
    score: int
    recommendation: str
    components: dict[str, float]
    weights: dict[str, float]
    notice: str
