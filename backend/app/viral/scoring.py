"""Explainable Viral Opportunity Score calculation.

All inputs are normalized indicators from 0 to 100. This module does not
collect live trend data and does not claim to predict or guarantee virality.
"""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class TrendSignals:
    momentum: float
    engagement: float
    freshness: float
    audience_fit: float
    evidence_quality: float
    competition_saturation: float


WEIGHTS = {
    "momentum": 0.25,
    "engagement": 0.20,
    "freshness": 0.15,
    "audience_fit": 0.20,
    "evidence_quality": 0.10,
    "competition_saturation": 0.10,
}


def _validate_signals(signals: TrendSignals) -> None:
    for name, value in asdict(signals).items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{name} must be a number between 0 and 100")
        if not 0 <= value <= 100:
            raise ValueError(f"{name} must be between 0 and 100")


def score_trend(signals: TrendSignals) -> dict:
    """Return a 0-100 score, component breakdown, and human-readable guidance.

    A high competition_saturation value is negative, so it is inverted.
    """
    _validate_signals(signals)
    components = {
        "momentum": round(signals.momentum * WEIGHTS["momentum"], 2),
        "engagement": round(signals.engagement * WEIGHTS["engagement"], 2),
        "freshness": round(signals.freshness * WEIGHTS["freshness"], 2),
        "audience_fit": round(signals.audience_fit * WEIGHTS["audience_fit"], 2),
        "evidence_quality": round(
            signals.evidence_quality * WEIGHTS["evidence_quality"], 2
        ),
        "competition_opportunity": round(
            (100 - signals.competition_saturation)
            * WEIGHTS["competition_saturation"],
            2,
        ),
    }
    score = round(sum(components.values()))
    if score >= 80:
        recommendation = "high_potential"
    elif score >= 60:
        recommendation = "promising"
    elif score >= 40:
        recommendation = "needs_validation"
    else:
        recommendation = "low_priority"

    return {
        "score": max(0, min(100, score)),
        "recommendation": recommendation,
        "components": components,
        "weights": WEIGHTS,
        "notice": (
            "An estimate for prioritization only. It is not a guarantee of views "
            "or viral reach. Validate signals against current, cited sources."
        ),
    }
