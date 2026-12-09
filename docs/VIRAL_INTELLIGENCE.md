# Viral Intelligence Engine

## Current capability

The backend exposes `POST /api/v1/trends/score`. It accepts a topic plus normalized indicators and returns an explainable score, recommendation, and component breakdown.

This endpoint scores supplied evidence; it does **not** fetch live trends yet. Do not enter invented values and present them as measured platform data.

## Request example

```json
{
  "topic": "Example topic to evaluate",
  "language": "en",
  "region": "global",
  "format": "shorts",
  "signals": {
    "momentum": 82,
    "engagement": 76,
    "freshness": 90,
    "audience_fit": 85,
    "evidence_quality": 70,
    "competition_saturation": 45
  }
}
```

Every signal must be between 0 and 100. The values should be derived from documented source observations and normalized by the future trend-source adapters.

## Score weights

| Signal | Weight | Meaning |
|---|---:|---|
| Momentum | 25% | How quickly interest appears to be increasing |
| Engagement | 20% | Observable interaction relative to exposure, when available |
| Freshness | 15% | How recent the topic or its new development is |
| Audience fit | 20% | Fit with the selected channel and intended audience |
| Evidence quality | 10% | Reliability and coverage of supporting sources |
| Competition opportunity | 10% | Inverse of saturation; lower saturation scores better |

Recommendation bands:

- 80–100: `high_potential`
- 60–79: `promising`
- 40–59: `needs_validation`
- 0–39: `low_priority`

The score is a prioritization aid, not a forecast or guarantee of views. The API returns the component contributions so users can understand why a topic received its score.

## Next implementation step

Add source adapters that gather permitted trend observations, preserve source URLs and timestamps, normalize metrics, and pass only evidence-backed values into this scoring endpoint.


## Smart Content Opportunity Finder

`POST /api/v1/opportunities/analyze` accepts 1–10 unique topic strings, language (`ar` or `en`), region, format, and an optional channel-specific audience-fit estimate (0–100).

The endpoint performs a YouTube Data API search for each topic and returns a ranked list with public video URLs, collection timestamps, sample view counts, and available engagement rates. It reuses the explainable score model. Missing metrics remain unavailable rather than being represented as measured zeroes.

Important limitations:

- Search results are ordered by publication date. One snapshot cannot establish view velocity, CTR, audience retention, or virality.
- The competition proxy is only the count of videos returned in that single search (up to 25); it is not total market competition or proof that a niche is easy to enter.
- Audience fit is neutral (50) unless the operator supplies an estimate based on their own channel and audience.
- The API key must remain server-side. Each topic causes a search and a statistics lookup, so quota use increases with topic count.
- Without a configured YouTube key, the endpoint returns HTTP 503; it does not substitute fabricated live data.
