# Development roadmap

## Milestone 1 — Foundation
- [x] Define product scope and architecture.
- [x] Establish repository documentation.
- [x] Add backend API skeleton and health endpoint.
- [x] Add unit tests for scoring and provider mapping.
- [x] Add GitHub Actions workflow for backend tests.
- [ ] Add configuration validation and structured logging.

## Milestone 2 — Trend intelligence
- [x] Define trend-source adapter interface.
- [x] Add source registry and provider readiness endpoint.
- [x] Implement explainable Viral Opportunity Score (0–100).
- [x] Implement first YouTube Data API v3 search adapter.
- [x] Preserve public video statistics, source URLs, and timestamps.
- [ ] Persist trend observations in PostgreSQL.
- [ ] Implement Arabic / English topic classification.
- [ ] Compare repeated observations to estimate momentum.
- [ ] Add Google Trends or another permitted source after API and terms review.
- [ ] Support daily scans and configurable refresh jobs.

## Milestone 3 — Research and scripts
- [ ] Build research brief schema with citations.
- [ ] Add Arabic and English script templates.
- [ ] Support Shorts and long-form scene structures.
- [ ] Add factuality and source-coverage checks.

## Milestone 4 — Production
- [ ] Add provider adapters for narration and media.
- [ ] Track media rights and attribution.
- [ ] Integrate FFmpeg rendering and subtitles.
- [ ] Make long-running jobs resumable.

## Milestone 5 — YouTube and learning
- [ ] Implement Google OAuth with secure token storage.
- [ ] Read channel metadata and authorized analytics.
- [ ] Prepare uploads with private / unlisted defaults.
- [ ] Require explicit approval before public publishing.
- [ ] Use CTR, retention, and engagement trends to improve recommendations.

## Milestone 6 — Product readiness
- [ ] Build Next.js dashboard.
- [ ] Add multi-channel support.
- [ ] Add usage limits and subscription foundations.
- [ ] Add deployment, monitoring, backups, and security review.

## Acceptance principles

A milestone is complete only when its behavior is tested, documented, and does not rely on fabricated metrics or hard-coded credentials.
