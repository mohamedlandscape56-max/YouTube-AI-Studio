# YouTube AI Studio

**An AI-powered, bilingual YouTube research and video-production workspace.**

YouTube AI Studio helps creators discover promising topics, research them responsibly, write Arabic and English scripts, prepare Shorts and long-form videos, and learn from channel analytics.

> Viral reach cannot be guaranteed. The Viral Opportunity Score is decision support based on observable signals, not a promise of views.

## Product direction

- Languages: Arabic and English, with culturally adapted writing.
- Formats: YouTube Shorts and long-form videos.
- Channel type: Mixed / multi-topic.
- Discovery: Global topic discovery with Arabic/English handling.
- Publishing: Private or unlisted by default; public publishing requires creator approval.

## Implemented backend capabilities

- FastAPI service with health and interactive API documentation.
- Explainable Viral Opportunity Score (0–100) with component weights.
- Trend-source registry and provider readiness endpoint.
- YouTube Data API v3 adapter for searching videos and retrieving available public view, like, and comment counts.
- Source URLs and collection/publication timestamps on observations.
- Unit tests and GitHub Actions backend test workflow.

The YouTube adapter requires a server-side `YOUTUBE_API_KEY`. See [docs/TREND_SOURCES.md](docs/TREND_SOURCES.md) for setup and interpretation limits.

## Planned modules

1. Viral Intelligence Engine — discover and compare topic opportunities.
2. Research Agent — produce sourced briefs with collection dates.
3. Script Agent — write adapted Arabic/English scripts for Shorts and long-form.
4. Production Engine — coordinate narration, licensed media, subtitles, and FFmpeg.
5. YouTube Manager — OAuth-based channel connection and controlled uploads.
6. Learning Loop — improve recommendations using authorized channel analytics.

## Architecture direction

- Frontend: Next.js
- Backend: Python + FastAPI
- Database: PostgreSQL
- Background jobs: Redis + Celery
- Video processing: FFmpeg
- YouTube integration: YouTube Data API v3 + Google OAuth

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), and [docs/TREND_SOURCES.md](docs/TREND_SOURCES.md).

## Local backend quick start

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: `http://127.0.0.1:8000/docs`

To enable YouTube search, set `YOUTUBE_API_KEY` in the backend process environment. Never commit credentials.

## Trust and safety

- Never promise virality or fabricate trend metrics.
- Distinguish public video counts from platform-wide trend signals.
- Cite research sources and record collection times.
- Use only licensed, public-domain, or creator-owned media.
- Never publish publicly without explicit user approval.
- Keep API keys, OAuth secrets, and tokens out of Git.

## License

MIT. See [LICENSE](LICENSE).
