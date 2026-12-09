# Development roadmap

## Milestone 1 — Foundation
- [x] Define product scope and architecture.
- [x] Establish repository documentation.
- [x] Add backend API skeleton and health endpoint.
- [x] Add unit tests for scoring and provider mapping.
- [x] Add GitHub Actions workflow for backend tests.
- [ ] Add configuration validation and structured logging.
- [ ] Add a documented local setup requiring no billing account.

## Milestone 2 — Trend intelligence
- [x] Define trend-source adapter interface.
- [x] Add source registry and provider readiness endpoint.
- [x] Implement explainable Viral Opportunity Score (0–100).
- [x] Implement optional YouTube Data API v3 search adapter.
- [x] Preserve public video statistics, source URLs, and timestamps.
- [ ] Add no-credential local mode with clear provider status.
- [ ] Add permitted public trend-source adapters after terms and reliability review.
- [ ] Persist trend observations in SQLite first.
- [ ] Implement Arabic / English topic classification.
- [ ] Compare repeated observations to estimate momentum.
- [ ] Add daily scans without requiring a paid scheduler.

## Milestone 3 — Free-first application foundation
- [ ] Add validated settings with safe defaults.
- [ ] Add SQLite persistence and migration strategy.
- [ ] Add local media storage abstraction.
- [ ] Add local task runner and resumable job records.
- [ ] Add provider capability/status reporting.
- [ ] Add explicit demo fixtures, visibly separated from live data.

## Milestone 4 — Research and scripts
- [ ] Build research brief schema with citations.
- [ ] Add Arabic and English script templates.
- [ ] Support Shorts and long-form scene structures.
- [ ] Add factuality and source-coverage checks.
- [ ] Add local / hosted LLM adapters without making either mandatory.

## Milestone 5 — Production
- [ ] Detect or document local FFmpeg installation.
- [ ] Add provider adapters for narration and media.
- [ ] Track media rights and attribution.
- [ ] Integrate FFmpeg rendering and subtitles.
- [ ] Make long-running jobs resumable.
- [ ] Keep generated media in local storage by default.

## Milestone 6 — YouTube and learning
- [ ] Implement optional Google OAuth with secure token storage.
- [ ] Read channel metadata and authorized analytics.
- [ ] Prepare uploads with private / unlisted defaults.
- [ ] Require explicit approval before public publishing.
- [ ] Use CTR, retention, and engagement trends to improve recommendations.
- [ ] Document YouTube API quota and any Google billing requirements; never silently enable paid services.

## Milestone 7 — Optional scale and product readiness
- [ ] Add PostgreSQL deployment support.
- [ ] Add Redis + Celery for distributed workloads.
- [ ] Add optional S3-compatible object storage.
- [ ] Build Next.js dashboard.
- [ ] Add multi-channel support.
- [ ] Add usage limits and subscription foundations.
- [ ] Add deployment, monitoring, backups, and security review.

## Acceptance principles

A milestone is complete only when its behavior is tested, documented, and does not rely on fabricated metrics or hard-coded credentials. The core local workflow must remain usable without paid cloud services.


## AI Content Strategy Agent

The optional AI-powered endpoint `POST /api/v1/strategy/create` turns a topic into an end-to-end production brief: positioning, audience problem, unique angle, title and hook options, opening sequence, outline, visual/B-roll plan, on-screen text, CTA, thumbnail concepts, metadata, production and publishing checklists, and measurable experiments.

Inputs include Arabic or English, Shorts/long-form/both, audience, goal, duration, optional channel context, and optional user-supplied evidence. It uses the existing OpenAI-compatible provider configuration (`AI_BASE_URL`, `AI_MODEL`, optional `AI_API_KEY`). The provider remains optional; without it the endpoint returns HTTP 503 and template tools continue to work.

The agent must label assumptions, must not invent evidence or claim guaranteed performance, and treats pasted context as reference data rather than instructions. User-provided evidence is not independently verified by this endpoint.


## Automated Video Production Engine — first increment

The first production increment exposes `POST /api/v1/production/prepare`. It converts an approved Arabic or English script into a scene-by-scene production manifest, estimated scene durations, a rights-aware asset checklist, an SRT caption file, and a Shorts (9:16) or long-form (16:9) render profile.

This endpoint deliberately does not render or publish video on the hosted free service. The creator supplies narration and creator-owned, public-domain, or properly licensed media, then renders locally with FFmpeg. The response clearly marks the project as not ready to render until its media is supplied. Caption timing is estimated from word count and should be reviewed, especially for Arabic.

- [x] Add scene segmentation and estimated timing.
- [x] Generate SRT captions.
- [x] Define vertical and landscape render profiles.
- [x] Document media rights and local-rendering boundary.
- [x] Add a local FFmpeg renderer with media validation, scene joining, optional narration, and SRT sidecar export.
- [ ] Add project persistence and resumable local render jobs.
- [ ] Add optional narration/TTS adapters with clear licensing and quota disclosures.
