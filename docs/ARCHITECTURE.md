# Architecture

## Design principles

1. **Local-first:** developers can run the initial product on their own machines.
2. **Free-first:** no paid cloud account, billing profile, or commercial AI subscription is mandatory for the core workflow.
3. **Provider-neutral:** AI, TTS, trend, storage, and publishing integrations sit behind adapters.
4. **Evidence-aware:** unavailable data stays unavailable; demo fixtures are labeled as demo data.
5. **Approval-gated:** public publishing requires explicit creator approval.

Free-first does not mean unlimited free usage. Local models require suitable hardware, and external free tiers may have quotas, rate limits, or changing terms.

## System overview

The initial local setup consists of a browser or future Next.js dashboard, FastAPI, trend intelligence and project services, SQLite, local media files, local FFmpeg, and optional provider adapters.

Production deployments may optionally replace selected components with PostgreSQL, Redis/Celery, S3-compatible storage, and hosted AI providers. These are scale-out choices, not prerequisites for the starter application.

## Main domain objects

- **Channel:** connected YouTube channel and its language / content preferences.
- **TrendCandidate:** topic, language, geography, evidence links, observed signals, timestamps, and score breakdown.
- **ResearchBrief:** claims, source references, collection dates, and unresolved questions.
- **VideoProject:** target format, selected topic, scripts, assets, render status, and approval state.
- **Asset:** media file, origin, license / permission metadata, and attribution requirements.
- **PublishJob:** upload metadata, visibility, approval record, and YouTube video ID.
- **PerformanceSnapshot:** authorized analytics measurements used by the learning loop.

## Storage strategy

- Start with SQLite for a simple single-user local setup.
- Keep database access behind a repository/service boundary so PostgreSQL can be added for production workloads.
- Store media on the local filesystem during development; never commit generated media to Git.
- Add cloud object storage only as an explicitly configured deployment option.
- Keep secrets in environment variables or a secret manager.

## Background work

The first local version should use simple, recoverable execution without requiring Redis. Add a queue abstraction and local task runner before introducing Redis/Celery as an optional distributed worker backend. Long-running tasks need checkpoints, retries, and idempotency before production use.

## Provider adapters

- **Trend sources:** return source-attributed observations, collection times, and provider limitations.
- **LLM:** support local inference (for example, through a separately installed local model runtime) and hosted providers through the same interface.
- **TTS:** support replaceable local/free-tier and hosted providers; report voice, language, and licensing limitations.
- **Media:** use creator-owned, public-domain, or properly licensed assets.
- **YouTube:** YouTube Data API and OAuth are optional. Missing credentials must not prevent the core API from starting.

A provider marked as demo or fixture must be visibly labeled and must never be presented as live trend data.

## Viral Opportunity Score

The score is a transparent heuristic from 0 to 100, not a prediction guarantee. Expose a breakdown covering momentum, engagement, freshness, competition, audience fit, and evidence quality. Missing signals must be marked unavailable, not silently treated as positive. Version the formula and weights.

## Agent boundaries

1. Trend discovery returns candidates and evidence; it does not write scripts.
2. Research validates claims and stores source references.
3. Script generation consumes an approved research brief.
4. Production consumes an approved script and rights-cleared assets.
5. YouTube publishing requires an explicit approval record.
6. Analytics reads only data authorized by the connected channel owner.

## Security

- Store secrets only in environment variables or a managed secret store.
- Use least-privilege OAuth scopes and encrypted token storage.
- Do not log access tokens, refresh tokens, or raw secrets.
- Validate uploads and file sizes; isolate media processing.
- Keep publishing private / unlisted unless the user explicitly approves public visibility.
- Add audit events for OAuth, upload, visibility changes, and approvals.
- Do not silently activate paid services or create billable cloud resources.

## Deployment direction

Begin with local development and document each optional external dependency. For production, separate API and workers, use durable database and object storage, add monitoring/backups, and perform a security review.


## Video production preparation

The first production API is a deterministic planning layer: `POST /api/v1/production/prepare` segments an approved script, estimates scene timing, emits SRT captions, and returns a render profile for vertical Shorts or horizontal long-form video. It does not fetch third-party media, render on the hosted API, or publish to YouTube.

Creators must supply narration and rights-cleared scene media. Local FFmpeg rendering is the intended next step because hosted free instances may have ephemeral storage, memory, CPU, and execution-time limits. The API response marks projects as not ready to render until the required media exists.
