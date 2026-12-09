import pytest

from app.viral.scoring import TrendSignals, score_trend


def test_score_rewards_strong_signals_and_low_competition():
    result = score_trend(
        TrendSignals(
            momentum=90,
            engagement=85,
            freshness=80,
            audience_fit=90,
            evidence_quality=95,
            competition_saturation=20,
        )
    )
    assert result["score"] == 86
    assert result["recommendation"] == "high_potential"


def test_high_competition_reduces_score():
    low_competition = score_trend(
        TrendSignals(80, 80, 80, 80, 80, 10)
    )
    high_competition = score_trend(
        TrendSignals(80, 80, 80, 80, 80, 90)
    )
    assert low_competition["score"] > high_competition["score"]


def test_rejects_out_of_range_values():
    with pytest.raises(ValueError):
        score_trend(TrendSignals(101, 50, 50, 50, 50, 50))
