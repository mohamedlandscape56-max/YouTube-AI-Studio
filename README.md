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
- **Free-first:** the core project must be usable locally without a paid cloud account, billing profile, or mandatory commercial AI subscription.

## Free-first operating model

Paid services are optional integrations, not startup requirements.

| Capability | Default path | Optional upgrade |
|---|---|---|
| API | Run FastAPI locally | Hosted API |
| Database | SQLite for local development | PostgreSQL for production |
| Media files | Local filesystem | S3-compatible / cloud storage |
| Video rendering | Local FFmpeg | Managed rendering |
| Background work | Local task execution | Redis + Celery |
| Language models | Replaceable adapter; local model where supported | Hosted model APIs |
| Narration | Pluggable local or free-tier TTS | Paid TTS |
| Trend data | Permitted public sources and user research | Optional API integrations |

Free tiers and local models may have quotas, hardware, licensing, rate-limit, or terms-of-service constraints. The app must report limitations clearly and must not bypass access controls or prohibited scraping.

## Implemented backend capabilities

- FastAPI service with health and interactive API documentation.
- Explainable Viral Opportunity Score (0–100).
- Trend-source registry and provider readiness endpoint.
- Optional YouTube Data API v3 adapter for video search and available public statistics.
- Source URLs and collection/publication timestamps.
- Unit tests and GitHub Actions backend test workflow.

The YouTube adapter requires a server-side YOUTUBE_API_KEY, but the core API starts without it. Google may require billing setup for some Cloud services or projects; do not enable paid services unless explicitly chosen. See [docs/TREND_SOURCES.md](docs/TREND_SOURCES.md).

## Planned modules

1. Viral Intelligence Engine — discover and compare topic opportunities.
2. Research Agent — produce sourced briefs with collection dates.
3. Script Agent — write adapted Arabic/English scripts for Shorts and long-form.
4. Production Engine — coordinate narration, licensed media, subtitles, and FFmpeg.
5. YouTube Manager — OAuth-based channel connection and controlled uploads.
6. Learning Loop — improve recommendations using authorized channel analytics.

## Architecture direction

- Frontend: Next.js (planned).
- Backend: Python + FastAPI.
- Local persistence: SQLite first; PostgreSQL optional.
- Background jobs: local execution first; Redis + Celery optional.
- Video processing and storage: local FFmpeg and local files first.
- AI / TTS: replaceable provider adapters, with local options where practical.
- YouTube integration: optional YouTube Data API v3 + Google OAuth.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), and [docs/TREND_SOURCES.md](docs/TREND_SOURCES.md).

## Local video rendering with FFmpeg

The production planner returns a JSON manifest and SRT captions. To create an MP4 locally:

1. Install FFmpeg and make sure the `ffmpeg` command is available in your terminal.
2. Save the JSON response from `POST /api/v1/production/prepare` as `production.json` inside a project folder.
3. Create a `media` folder beside that JSON file. Add one image or video per scene, matching each scene's `asset_filename`. Supported files: JPG, JPEG, PNG, WEBP, MP4, MOV, MKV, and WEBM. You may edit the filename in the JSON to match your chosen asset.
4. Optionally add a narration audio file such as `narration.wav` or `narration.mp3`.
5. From the `backend` directory, run:

```bash
python render_video.py --manifest ../my-video/production.json --project-dir ../my-video --output ../my-video/output.mp4 --voiceover ../my-video/narration.mp3
```

Omit `--voiceover` to create a silent video. The renderer creates an SRT sidecar file when captions are present. It scales and crops media to the selected 9:16 or 16:9 profile, then joins the scenes using H.264/AAC. Rendering speed depends on the computer and source media. Arabic captions are provided as a separate UTF-8 SRT file; review their timing and display in your video editor before publishing.

The renderer accepts only media files inside the project folder, does not download external assets, and never uploads or publishes videos. Use creator-owned, public-domain, or properly licensed media. Keep a backup of your source assets.

## Local backend quick start

1. Enter the backend directory.
2. Create and activate a Python virtual environment.
3. Install dependencies from requirements.txt.
4. Run: uvicorn app.main:app --reload
5. Open http://127.0.0.1:8000/docs

The API starts without a YouTube API key. Live YouTube search reports an unconfigured provider until YOUTUBE_API_KEY is set in the backend environment. Never commit credentials.

## Trust and safety

- Never promise virality or fabricate trend metrics.
- Distinguish public video counts from platform-wide trend signals.
- Cite research sources and record collection times.
- Use only licensed, public-domain, or creator-owned media.
- Never publish publicly without explicit user approval.
- Keep API keys, OAuth secrets, and tokens out of Git.
- Do not make paid cloud services mandatory for local development.
- Respect source rate limits, licenses, and terms of service.

## License

MIT. See [LICENSE](LICENSE).


## Social OAuth deployment configuration

TikTok and Instagram OAuth require HTTPS callback URLs and provider-approved developer apps. Configure these values as **server-side environment variables/secrets** on the hosting provider; never commit them to GitHub:

- `PUBLIC_BASE_URL` — the public HTTPS base URL of this deployment.
- `TIKTOK_CLIENT_KEY` and `TIKTOK_CLIENT_SECRET` — TikTok developer app credentials.
- `INSTAGRAM_APP_ID` and `INSTAGRAM_APP_SECRET` — Meta developer app credentials for Instagram Login.
- `SOCIAL_OAUTH_STATE_SECRET` — a random secret of at least 32 characters.
- `SOCIAL_TOKEN_ENCRYPTION_KEY` — a valid Fernet key; keep it stable because existing tokens depend on it.
- `SOCIAL_TOKEN_DB_PATH=/var/data/social_tokens.db` — database path on persistent storage.

On Render, attach a persistent disk mounted at `/var/data` before using account connections. Without persistent storage, OAuth states and encrypted account tokens may be lost on redeploy/restart. Do not rotate the encryption key unless you are prepared to reconnect accounts or migrate stored tokens.

Instagram Login requires a professional Creator or Business account and the `instagram_business_basic` and `instagram_business_content_publish` permissions. TikTok direct posting requires approval for `video.publish`; unaudited apps may be restricted to private posts. Account connection alone does not publish content. Publishing remains disabled in this project until a separate approval-gated workflow is implemented and tested.
