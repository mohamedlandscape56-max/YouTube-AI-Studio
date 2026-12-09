# Trend source adapters

The Viral Intelligence Engine defines a provider contract in `backend/app/viral/sources/base.py`.

## YouTube Data API v3 adapter

The first real provider is implemented in `backend/app/viral/sources/youtube_data.py`.

- Reads the server-side `YOUTUBE_API_KEY` environment variable.
- Uses `search.list` to find recent videos for a topic.
- Uses `videos.list` to retrieve available public statistics.
- Preserves each video's URL, publication timestamp, collection timestamp, query language, and region.
- Returns view, like, and comment counts only when YouTube provides those fields.
- Handles provider errors without returning the API key.

API endpoints:

- `GET /api/v1/trends/sources` — provider readiness.
- `GET /api/v1/trends/youtube/search?q=topic&language=en&region=US` — video observations.

Use `region=global` to omit the country filter. YouTube's search API can still return results in other languages even when a relevance language is specified.

## Configure locally

1. Enable YouTube Data API v3 in a Google Cloud project.
2. Create an API key and restrict it to the YouTube Data API.
3. Set `YOUTUBE_API_KEY` in the backend process environment.
4. Never commit the real key or paste it into source files.

A sample environment file is provided as `.env.example`. Copy it to `.env` for local use and keep `.env` private.

## Important interpretation limits

A single search snapshot is not a trend velocity measurement. It is a sample of videos returned by YouTube search, with public statistics at collection time. To estimate growth, the system must store repeated observations of the same videos or topic over time and compare them using consistent sampling rules.

The adapter does not claim to measure platform-wide search volume, impressions, click-through rate, or audience retention. Those metrics are not generally available for arbitrary public videos through this public search flow.

## Quota and reliability

YouTube documents a separate daily quota bucket for `search.list`; quota limits and costs can change. Keep result counts bounded, avoid unnecessary repeated searches, cache results, and surface quota errors rather than silently retrying in a loop. Review the current [YouTube Data API quota documentation](https://developers.google.com/youtube/data/determine_quota_cost) before production deployment.

## Future providers

Additional providers can be registered through the same interface after reviewing API access, terms, language/region coverage, metric definitions, and data retention rules.
