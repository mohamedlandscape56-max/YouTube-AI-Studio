# Trend source adapters

The Viral Intelligence Engine uses a provider contract in `app/viral/sources/base.py`. Each provider must identify itself, declare whether it is live, and return observations with source attribution and collection/observation timestamps.

## Current state

- A registry is available for registering providers.
- The placeholder `live_trend_provider` is deliberately marked disconnected.
- Disconnected providers return an empty observation list.
- `GET /api/v1/trends/sources` reports provider connection status.
- No live source is currently connected, and the API does not generate sample topics that could be mistaken for real trends.

## Provider acceptance requirements

Before a provider can be marked live, its implementation must:
1. Use an authorized API or permitted data source.
2. Preserve source URL, source name, observation time, and collection time.
3. Handle rate limits, outages, and provider errors.
4. Avoid scraping prohibited or private data.
5. Normalize metrics with documented definitions before scoring.
6. Include tests with mocked provider responses.

The next integration should be selected based on API availability, terms of service, geographic/language coverage, and whether it exposes comparable engagement or popularity signals.
