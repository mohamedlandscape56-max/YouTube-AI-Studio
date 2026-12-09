# YouTube AI Studio

**An AI-powered, bilingual YouTube research and video-production workspace.**

YouTube AI Studio is designed to help creators discover promising topics, research them responsibly, write Arabic and English scripts, prepare Shorts and long-form videos, and learn from channel analytics.

> Viral reach cannot be guaranteed. The Viral Opportunity Score is an estimate based on observable signals and should be treated as decision support, not a promise of views.

## Product vision

- **Languages:** Arabic and English, with culturally adapted writing rather than literal translation.
- **Formats:** YouTube Shorts and long-form videos.
- **Channel type:** Mixed / multi-topic.
- **Trend discovery:** Global discovery with Arabic- and English-language classification.
- **Cadence:** Daily trend scans plus ongoing refreshes when configured.
- **Publishing safety:** Videos remain private or unlisted by default. Public publishing requires explicit creator approval.

## Core modules

1. **Viral Intelligence Engine** — discovers rising topics and evaluates freshness, engagement signals, competition, audience fit, and available evidence.
2. **Research Agent** — builds sourced research briefs with links and collection dates.
3. **Script Agent** — creates hooks, scene plans, calls to action, and adapted Arabic/English scripts.
4. **Production Engine** — coordinates narration, licensed or creator-owned media, subtitles, and FFmpeg rendering.
5. **YouTube Manager** — connects through Google OAuth and the YouTube Data API; prepares uploads and respects approval settings.
6. **Learning Loop** — uses authorized channel analytics such as impressions, CTR, retention, and engagement to improve future recommendations.

## Planned architecture

- Frontend: Next.js
- Backend API: Python + FastAPI
- Persistence: PostgreSQL
- Background jobs: Redis + Celery
- Video processing: FFmpeg
- Integrations: provider adapters for AI, speech, and media generation
- YouTube: YouTube Data API v3 + Google OAuth

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md).

## Repository status

This repository is at the initial foundation stage. The first implementation milestone is a small, testable backend API and documented interfaces. Integrations requiring credentials will remain optional and must be configured through environment variables or a secret manager.

## Local backend quick start

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/health` to check the API.

## Safety and trust principles

- Never promise virality or fabricate trend metrics.
- Cite research sources and record when information was collected.
- Use only licensed, public-domain, or creator-owned media.
- Do not copy another creator's scripts or videos.
- Never publish publicly without explicit user approval.
- Keep API keys, OAuth client secrets, and tokens out of Git.

## License

MIT. See [LICENSE](LICENSE).
